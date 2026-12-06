//! Desktop-owned installation of the existing Python observer. No trust bypass.
use std::{io::{Read, Write}, path::PathBuf, process::{Command, Stdio}, sync::Mutex, time::{Duration, Instant}};
use serde::{Deserialize, Serialize};
use tauri::Manager;
const INSTALLER: &str = include_str!("../../../integrations/codex/install_hooks.py");
const ADAPTER: &str = include_str!("../../../integrations/codex/pet_hook.py");
static INSTALL_LOCK: Mutex<()> = Mutex::new(());

pub(super) fn connection_dir() -> Result<PathBuf, String> {
    #[cfg(target_os = "macos")]
    { return Ok(PathBuf::from(std::env::var_os("HOME").ok_or("无法定位用户目录")?).join("Library/Application Support/YIERBUBU Codex")); }
    #[cfg(windows)]
    { return Ok(PathBuf::from(std::env::var_os("APPDATA").ok_or("无法定位用户配置目录")?).join("YIERBUBU Codex")); }
    #[cfg(not(any(target_os = "macos", windows)))]
    Err("自动配置目前支持 macOS 和 Windows".into())
}
fn codex_home() -> Result<PathBuf, String> {
    if let Some(path) = std::env::var_os("CODEX_HOME") {
        let path = PathBuf::from(path);
        if !path.is_absolute() { return Err("CODEX_HOME 必须是绝对路径".into()); }
        return Ok(path);
    }
    let home = std::env::var_os(if cfg!(windows) { "USERPROFILE" } else { "HOME" }).ok_or("无法定位 Codex 配置目录")?;
    Ok(PathBuf::from(home).join(".codex"))
}
fn command(program: &str) -> Command {
    #[allow(unused_mut)]
    let mut cmd = Command::new(program);
    #[cfg(windows)] {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x08000000);
    }
    cmd
}
fn run(mut cmd: Command, input: Option<&[u8]>, timeout: Duration) -> Result<(bool, String), String> {
    cmd.stdin(if input.is_some() { Stdio::piped() } else { Stdio::null() }).stdout(Stdio::piped()).stderr(Stdio::null());
    let mut child = cmd.spawn().map_err(|_| "无法启动 Python".to_string())?;
    if let Some(data) = input {
        let result = child.stdin.take().unwrap().write_all(data);
        if result.is_err() { let _ = child.kill(); let _ = child.wait(); return Err("无法运行配置脚本".into()); }
    }
    let started = Instant::now();
    loop {
        if let Some(status) = child.try_wait().map_err(|_| "无法读取配置结果")? {
            let mut text = String::new();
            child.stdout.take().unwrap().take(16_384).read_to_string(&mut text).map_err(|_| "配置结果无效")?;
            return Ok((status.success(), text));
        }
        if started.elapsed() >= timeout { let _ = child.kill(); let _ = child.wait(); return Err("配置超时，请重试".into()); }
        std::thread::sleep(Duration::from_millis(40));
    }
}
fn python() -> Result<(String, Vec<String>), String> {
    let mut candidates: Vec<(&str, Vec<String>)> = vec![];
    #[cfg(target_os = "macos")]
    {
        for path in ["/opt/homebrew/bin/python3", "/usr/local/bin/python3", "/Library/Developer/CommandLineTools/usr/bin/python3"] {
            if std::path::Path::new(path).is_file() { candidates.push((path, vec![])); }
        }
    }
    if cfg!(windows) { candidates.push(("py", vec!["-3".into()])); candidates.push(("python", vec![])); }
    candidates.push(("python3", vec![]));
    for (path, args) in candidates {
        let mut cmd = command(path);
        cmd.args(&args).args(["-c", "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"]);
        if matches!(run(cmd, None, Duration::from_secs(3)), Ok((true, _))) { return Ok((path.into(), args)); }
    }
    Err("未找到 Python 3.9 或更新版本。请先从 python.org 安装 Python，再点击一键配置；无需手动修改 Hooks。".into())
}
#[derive(Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct SetupResult { changed: bool, backup_path: Option<String>, hooks_path: String }
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct SetupStatus { configured: bool, hooks_path: String }
#[tauri::command]
pub fn get_ai_setup_status(window: tauri::WebviewWindow) -> Result<SetupStatus, String> {
    if window.label() != "settings" { return Err("请从桌宠设置操作".into()); }
    let root = connection_dir()?;
    let hooks = codex_home()?.join("hooks.json");
    Ok(SetupStatus { configured: super::connection_settings().is_ok() && root.join("hook.py").is_file()
        && root.join("pet_hook.py").is_file() && hooks.is_file(), hooks_path: hooks.display().to_string() })
}
fn install() -> Result<SetupResult, String> {
    let _lock = INSTALL_LOCK.try_lock().map_err(|_| "正在配置，请稍候")?;
    let root = connection_dir()?;
    let home = codex_home()?;
    install_at(root, home)
}
fn install_at(root: PathBuf, home: PathBuf) -> Result<SetupResult, String> {
    let (program, args) = python()?;
    let payload = serde_json::to_vec(&serde_json::json!({"root":root,"codexHome":home,"adapter":ADAPTER})).map_err(|_| "无法准备配置")?;
    let mut cmd = command(&program); cmd.args(args).args(["-c", INSTALLER]);
    let (success, output) = run(cmd, Some(&payload), Duration::from_secs(20))?;
    let result: serde_json::Value = serde_json::from_str(&output).map_err(|_| "配置未完成，请检查 Python 是否正常安装")?;
    if !success { return Err(result["error"].as_str().unwrap_or("配置失败，原配置已保留").into()); }
    serde_json::from_value(result).map_err(|_| "配置结果无效".into())
}
#[tauri::command]
pub async fn configure_ai_hooks(window: tauri::WebviewWindow) -> Result<SetupResult, String> {
    if window.label() != "settings" { return Err("请从桌宠设置操作".into()); }
    let result = tauri::async_runtime::spawn_blocking(install).await.map_err(|_| "配置任务异常退出")??;
    let app = window.app_handle();
    crate::desktop::set_pet_preference(app.clone(), app.state::<crate::desktop::Desktop>(),
        crate::desktop::PreferenceChange::AiCompanion(true))
        .map_err(|e| format!("脚本已配置，但联动未开启：{e}。请处理后开启联动开关。"))?;
    Ok(result)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn embedded_installer_runs_without_repository_scripts() {
        let dir = std::env::temp_dir().join(format!("yierbubu-setup-{}-{}", std::process::id(), super::super::now_ms()));
        let root = dir.join("support"); let home = dir.join("codex");
        let first = install_at(root.clone(), home.clone()).unwrap();
        assert!(first.changed);
        assert!(home.join("hooks.json").is_file());
        assert_eq!(std::fs::read_to_string(root.join("pet_hook.py")).unwrap(), ADAPTER);
        let second = install_at(root, home).unwrap();
        assert!(!second.changed);
        std::fs::remove_dir_all(dir).unwrap();
    }
}
