// T-RUAN-0032: a host and port reach probe through the door, so a Debian route failure is
// diagnosed from the host before the door is blamed. One ping answer and one TCP answer are
// returned side by side so each is quoted with its own result.

use serde_json::{json, Value};
use std::net::{Ipv4Addr, SocketAddr, TcpStream};
use std::process::Command;
use std::time::{Duration, Instant};

pub fn probe(host: &str, port: u16, ticket: &str) -> Value {
    if ticket.trim().is_empty() {
        return json!({ "held": false, "refusal": "reach-act-not-ticketed",
                       "detail": "a reach probe is an act and needs a ticket", "host": host, "port": port });
    }
    let ip: Ipv4Addr = match host.parse() {
        Ok(ip) => ip,
        Err(_) => return json!({ "held": false, "refusal": "reach-host-refused",
                                 "detail": format!("{host} is not an IPv4 address"), "ticket": ticket }),
    };
    if port == 0 {
        return json!({ "held": false, "refusal": "reach-port-refused",
                       "detail": "a port must be 1 to 65535", "host": host, "ticket": ticket });
    }
    let ping_started = Instant::now();
    let mut ping_command = Command::new("ping");
    if cfg!(windows) {
        ping_command.args(["-n", "1", "-w", "3000", &ip.to_string()]);
    } else {
        ping_command.args(["-c", "1", "-W", "3", &ip.to_string()]);
    }
    let ping = match ping_command.output() {
        Ok(output) => json!({
            "reachable": output.status.success(),
            "exit": output.status.code(),
            "millis": ping_started.elapsed().as_millis() as u64,
            "stdout": String::from_utf8_lossy(&output.stdout).to_string(),
            "stderr": String::from_utf8_lossy(&output.stderr).to_string(),
        }),
        Err(error) => json!({
            "reachable": false,
            "exit": Value::Null,
            "millis": ping_started.elapsed().as_millis() as u64,
            "stdout": "",
            "stderr": format!("ping not run: {error}"),
        }),
    };
    let target = SocketAddr::from((ip, port));
    let tcp_started = Instant::now();
    let tcp = match TcpStream::connect_timeout(&target, Duration::from_secs(6)) {
        Ok(stream) => {
            drop(stream);
            json!({ "open": true, "state": "open", "error": "", "millis": tcp_started.elapsed().as_millis() as u64 })
        }
        Err(error) => {
            let state = if error.kind() == std::io::ErrorKind::TimedOut {
                "timed-out"
            } else if error.kind() == std::io::ErrorKind::ConnectionRefused {
                "refused"
            } else {
                "unreachable"
            };
            json!({ "open": false, "state": state, "error": error.to_string(),
                    "millis": tcp_started.elapsed().as_millis() as u64 })
        }
    };
    let ping_reachable = ping.get("reachable").and_then(Value::as_bool).unwrap_or(false);
    let port_state = tcp.get("state").and_then(Value::as_str).unwrap_or("unknown");
    json!({
        "held": true,
        "refusal": Value::Null,
        "host": host,
        "port": port,
        "ping": ping,
        "port_check": tcp,
        "detail": format!("host {host} ping reachable {ping_reachable}; port {port} {port_state}"),
        "ticket": ticket,
    })
}

pub fn guards() -> Vec<(bool, &'static str, String)> {
    let ticket = "T-RUAN-0032 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager";
    let no_ticket = probe("127.0.0.1", 22, "");
    let bad_host = probe("not-an-ip", 22, ticket);
    let bad_port = probe("127.0.0.1", 0, ticket);
    let case = (
        no_ticket.get("refusal").and_then(Value::as_str) == Some("reach-act-not-ticketed")
            && bad_host.get("refusal").and_then(Value::as_str) == Some("reach-host-refused")
            && bad_port.get("refusal").and_then(Value::as_str) == Some("reach-port-refused"),
        "a-reach-probe-refuses-bad-input",
        format!("no ticket answered {:?}, bad host answered {:?}, bad port answered {:?}",
                no_ticket.get("refusal"), bad_host.get("refusal"), bad_port.get("refusal")),
    );
    vec![case]
}
