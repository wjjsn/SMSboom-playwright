import subprocess
import sys
import time

phone="13888888888"
# 配置区域：(脚本名, 参数列表)
TASKS = [
    ("playwright/send_captcha/ali_tongyi.py", [phone]),
    ("playwright/send_captcha/deepseek.py", [phone]),
    ("playwright/send_captcha/glm.py", [phone]),
    ("playwright/send_captcha/tencent_yuanbao.py", [phone]),
]

processes = []

print("="*40)
print(f"🚀 正在启动 {len(TASKS)} 个任务...")
print("="*40)

try:
    for script_name, args in TASKS:
        # 构建命令：[python解释器路径, 脚本名, 参数1, 参数2...]
        cmd = [sys.executable, script_name] + args
        
        # 启动进程
        # stdout=None 表示直接共享当前终端的输出
        p = subprocess.Popen(cmd)
        processes.append(p)
        print(f"✅ 已启动: {script_name} {' '.join(args)}")

    print("\n💡 提示: 所有脚本运行中。按下 Ctrl+C 可一键关闭所有脚本。\n")

    # 循环等待，直到手动中断
    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n🛑 接收到关闭指令，正在清理子进程...")
    for p in processes:
        try:
            p.terminate() # 发送终止信号
        except Exception:
            pass
    print("✨ 所有脚本已安全退出。")
    sys.exit(0)