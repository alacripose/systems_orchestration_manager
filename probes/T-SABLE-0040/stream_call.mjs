import net from "node:net";

const args = process.argv.slice(2);
if (args.length < 5 || args[3] !== "--") {
  console.error("usage: node stream_call.mjs <port> <program> <ticket> -- <runner args...>");
  process.exit(2);
}
const port = Number(args[0]);
const program = args[1];
const ticket = args[2];
const runnerArgs = args.slice(4);
const request = { stream: true, method: "run_script", params: { program, args: runnerArgs, ticket } };
const socket = net.connect(port, "127.0.0.1", () => {
  socket.write(JSON.stringify(request) + "\n");
});
let buffer = "";
socket.on("data", (chunk) => {
  buffer += chunk.toString("utf8");
  const index = buffer.indexOf("\n");
  if (index >= 0) {
    const line = buffer.slice(0, index);
    socket.end();
    try {
      const frame = JSON.parse(line);
      process.stdout.write(JSON.stringify(frame.body ?? frame, null, 2) + "\n");
      process.exit(0);
    } catch (error) {
      process.stderr.write(line + "\n");
      process.exit(2);
    }
  }
});
socket.on("error", (error) => {
  console.error("stream-call-failed: " + error.message);
  process.exit(2);
});
setTimeout(() => {
  console.error("stream-call-timeout");
  process.exit(2);
}, 55000);
