use std::process::Command;

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const CHECK: &str = "F:/Documents/systems_orchestration_manager/lives/sable/build/check-program-table.exe";

fn main() {
    println!("test=program-table-path-absent");
    println!("check_binary={}", CHECK);
    let output = match Command::new(CHECK).current_dir(OFFICE).output() {
        Ok(output) => output,
        Err(error) => {
            println!("state=fail");
            println!("detail=spawn-failed: {error}");
            std::process::exit(1);
        }
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let code = output.status.code().unwrap_or(-1);
    let has_refusal = stdout.contains("refusal=program-table-path-absent");
    let has_none = stdout.contains("door_table_path=none");
    let has_current = stdout.contains("program-table-current");
    println!("exit_code={}", code);
    println!("stdout_has_refusal={}", has_refusal);
    println!("stdout_has_door_table_path_none={}", has_none);
    println!("stdout_has_program_table_current={}", has_current);
    if code == 3 && has_refusal && has_none && !has_current {
        println!("state=pass");
        std::process::exit(0);
    }
    println!("state=fail");
    std::process::exit(1);
}
