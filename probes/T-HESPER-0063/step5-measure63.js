const H = require('./door63.js');
const fs = require('fs');
H.runScript(H.lane + '/free-space63.py', 'free-space-63-running', 'systems_orchestration_manager');
H.runScript(H.lane + '/probe-data63.py', 'data-live-probe63-after-session1', 'systems_orchestration_manager');
const pr = JSON.parse(fs.readFileSync(H.lane + '/data-live-probe63-after-session1.json', 'utf8'));
const pj = JSON.parse(pr.stdout || '{}');
fs.writeFileSync(H.lane + '/data-live-after-session163.json', JSON.stringify(pj, null, 2));
H.doorList(H.root + '/lives/hesper/tools/kiroku/data-live', 'data-live-list63-after-session1', 'systems_orchestration_manager');
H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'live-config63-after-session1', 'ala-gemini');
const os = JSON.parse(fs.readFileSync(H.lane + '/osprobe-after-session1.json', 'utf8'));
const procs = Array.isArray(os.kiroku_processes) ? os.kiroku_processes : (os.kiroku_processes ? [os.kiroku_processes] : []);
const daemon = procs.find(p => p.name === 'kiroku.exe' && p.command_line && !p.command_line.includes(' mcp')) || procs[0] || null;
const meas = {
  measured_at_utc: new Date().toISOString(),
  data_dir: 'lives/hesper/tools/kiroku/data-live',
  data_dir_total_bytes: pj.total_bytes,
  data_dir_file_count: pj.file_count,
  data_dir_files: pj.files.map(x => ({ rel: x.rel, bytes: x.bytes, sha256: x.sha256 })),
  data_dir_probe_checked_at_utc: pj.checked_at_utc,
  daemon_memory: daemon ? { pid: daemon.pid, name: daemon.name, command_line: daemon.command_line, executable_path: daemon.executable_path, working_set_bytes: daemon.working_set_bytes, peak_working_set_bytes: daemon.peak_working_set_bytes, private_memory_bytes: daemon.private_memory_bytes, handles: daemon.handles, threads: daemon.threads, start_time: daemon.start_time } : null,
  os_probe_checked_at_utc: os.checked_at_utc,
  os_probe_method: os.method,
  os_probe_listener_47731: os.listener_47731
};
fs.writeFileSync(H.lane + '/measurements63.json', JSON.stringify(meas, null, 2));
console.log(JSON.stringify({ total_bytes: pj.total_bytes, file_count: pj.file_count, daemon: meas.daemon_memory, listener: os.listener_47731, probe_time: pj.checked_at_utc, os_time: os.checked_at_utc }, null, 2));
