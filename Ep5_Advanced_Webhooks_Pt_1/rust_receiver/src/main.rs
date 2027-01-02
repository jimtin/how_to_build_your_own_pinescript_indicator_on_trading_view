// How to Build Your Own TradingView Indicators in PineScript
// Episode 5 — "Build a Rust Receiver" by AppnologyJames
// Article URL: https://appnologyjames.medium.com/upgrade-your-trading-with-tradingview-and-ai-integration-advanced-webhooks-pt-1-a95c896d2c68
// Main GitHub repo: https://github.com/jimtin/how_to_build_your_own_pinescript_indicator_on_trading_view

//! TradeOxy • Episode 5 • Build a Rust webhook receiver
use axum::{
    Json, Router,
    body::Bytes,
    extract::{FromRequest, Request, State},
    http::{StatusCode, header::CONTENT_TYPE},
    response::IntoResponse,
    routing::post,
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{fs, net::Ipv4Addr, path::Path, sync::Arc, time::Instant};
use subtle::ConstantTimeEq;
use tokio::net::TcpListener;

type Rejection = (StatusCode, &'static str);

// 1. Read the same .env file as webhook_tester.py.
fn setting<'a>(contents: &'a str, name: &str) -> Result<&'a str, String> {
    let mut values = contents.lines().filter_map(|line| {
        let line = line.trim();
        let (key, value) = line
            .strip_prefix("export ")
            .unwrap_or(line)
            .split_once('=')?;
        (key.trim() == name).then(|| value.trim())
    });
    let missing = || format!("Set {name} in the .env file beside webhook_tester.py.");
    let value = values.next().ok_or_else(missing)?;
    if values.next().is_some() {
        return Err(format!("Keep only one {name} entry in .env."));
    }

    // Treat the secret as literal text. A # inside a quoted value is part of it.
    let value = match value.chars().next() {
        Some(quote @ ('\'' | '"')) => {
            let (text, rest) = value[1..].split_once(quote).ok_or_else(missing)?;
            if !rest.trim().is_empty() && !rest.trim_start().starts_with('#') {
                return Err(missing());
            }
            text
        }
        _ => {
            let end = value
                .find(" #")
                .or_else(|| value.find("\t#"))
                .unwrap_or(value.len());
            value[..end].trim_end()
        }
    };
    if value.trim().is_empty() {
        return Err(missing());
    }
    Ok(value)
}

fn settings(contents: &str) -> Result<(&str, u16), String> {
    let secret = setting(contents, "WEBHOOK_SECRET")?;
    if secret.chars().count() > 256 || secret.contains(char::is_control) {
        return Err("WEBHOOK_SECRET must contain 1–256 printable characters.".into());
    }

    let number = setting(contents, "WEBHOOK_PORT")?;
    let port = number
        .parse::<u16>()
        .ok()
        .filter(|&p| p > 0 && number.len() <= 5 && number.bytes().all(|b| b.is_ascii_digit()))
        .ok_or("Set WEBHOOK_PORT to a number between 1 and 65535 in .env.")?;
    Ok((secret, port))
}

// 2. Identify this receiver before the Python tester sends its secret.
async fn identify() -> impl IntoResponse {
    (StatusCode::NO_CONTENT, [("X-Webhook-Receiver", "TradeOxy")])
}

// 3. Read one TradingView alert. Missing fields get empty values that fail validation.
#[derive(Default, Deserialize)]
#[serde(default)]
struct Alert {
    secret: Value,
    direction: String,
    symbol: String,
    timeframe: String,
    price: f64,
    sma1: f64,
    sma2: f64,
}

async fn read_alert(request: Request) -> Result<Alert, Rejection> {
    let content_type = request
        .headers()
        .get(CONTENT_TYPE)
        .and_then(|h| h.to_str().ok())
        .unwrap_or("");
    let mime = content_type.split(';').next().unwrap_or("").trim();
    if !mime.eq_ignore_ascii_case("application/json") {
        return Err((StatusCode::UNSUPPORTED_MEDIA_TYPE, "Send application/json"));
    }

    let bytes = Bytes::from_request(request, &())
        .await
        .map_err(|error| (error.status(), "Cannot read request body"))?;

    // Accept named fields only. Never send the parser's raw input back to the caller.
    match serde_json::from_slice(&bytes) {
        Ok(alert) if bytes.trim_ascii_start().starts_with(b"{") => Ok(alert),
        Ok(_) => Err((StatusCode::UNPROCESSABLE_ENTITY, "Send one JSON object")),
        Err(e) if e.is_data() && serde_json::from_slice::<Value>(&bytes).is_ok() => Err((
            StatusCode::UNPROCESSABLE_ENTITY,
            "Invalid or duplicate alert field",
        )),
        Err(_) => Err((StatusCode::BAD_REQUEST, "Invalid JSON")),
    }
}

// 4. Check the secret and produce a safe, readable summary for the terminal.
impl Alert {
    fn validate(&self, expected: &str) -> Result<String, Rejection> {
        let supplied = self.secret.as_str().unwrap_or_default();
        if !bool::from(supplied.as_bytes().ct_eq(expected.as_bytes())) {
            return Err((StatusCode::UNAUTHORIZED, "Invalid webhook secret"));
        }

        let invalid = StatusCode::UNPROCESSABLE_ENTITY;
        let direction = match self.direction.as_str() {
            "bullish" => "Bullish",
            "bearish" => "Bearish",
            _ => return Err((invalid, "Direction must be bullish or bearish")),
        };
        for (text, error) in [
            (&self.symbol, "Invalid or missing symbol"),
            (&self.timeframe, "Invalid or missing timeframe"),
        ] {
            if text.is_empty() || text.len() > 64 || !text.bytes().all(|b| b.is_ascii_graphic()) {
                return Err((invalid, error));
            }
        }
        for (value, error) in [
            (self.price, "Price must be positive"),
            (self.sma1, "SMA 1 must be positive"),
            (self.sma2, "SMA 2 must be positive"),
        ] {
            if !value.is_finite() || value <= 0.0 {
                return Err((invalid, error));
            }
        }

        // Show 152.350 for USDJPY without losing precision on smaller prices.
        let mut price = self.price.to_string();
        if price
            .split_once('.')
            .is_none_or(|(_, digits)| digits.len() <= 3)
        {
            price = format!("{:.3}", self.price);
        }
        let summary = format!(
            "{direction} alert for {} at a price of {price} received",
            self.symbol
        );
        Ok(summary.replace(expected, "[redacted]"))
    }
}

// 5. Return a clear JSON response for each delivery. Never log the request body.
async fn webhook(State(secret): State<Arc<str>>, request: Request) -> impl IntoResponse {
    let start = Instant::now();
    let result = read_alert(request)
        .await
        .and_then(|alert| alert.validate(&secret));
    let (status, message, reply) = match result {
        Ok(summary) => (StatusCode::OK, summary, json!({"status": "accepted"})),
        Err((status, reason)) => (
            status,
            format!("Rejected: {reason}"),
            json!({"error": reason}),
        ),
    };
    let ms = start.elapsed().as_secs_f64() * 1000.0;
    println!("HTTP {} | {message} | {ms:.2} ms", status.as_u16());
    (status, Json(reply))
}

// 6. Only listen on this computer. A tunnel can forward traffic to this address.
fn application(secret: &str) -> Router {
    Router::new()
        .route("/webhook", post(webhook).options(identify))
        .with_state(Arc::<str>::from(secret))
}

async fn bind(port: u16) -> Result<TcpListener, String> {
    TcpListener::bind((Ipv4Addr::LOCALHOST, port))
        .await
        .map_err(|_| {
            format!("Cannot bind 127.0.0.1:{port}. Stop the other receiver or change WEBHOOK_PORT.")
        })
}

async fn serve(listener: TcpListener, secret: &str) -> std::io::Result<()> {
    println!(
        "TradeOxy listening at http://{}/webhook",
        listener.local_addr()?
    );
    axum::serve(listener, application(secret)).await
}

#[tokio::main]
async fn main() -> Result<(), String> {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../.env");
    let contents = fs::read_to_string(path).map_err(
        |_| "Cannot read .env. Put it beside webhook_tester.py and check its permissions.",
    )?;
    let (secret, port) = settings(&contents)?;
    serve(bind(port).await?, secret)
        .await
        .map_err(|e| e.to_string())
}
