import tkinter as tk
from tkinter import messagebox, ttk
import os
import subprocess
import threading
import time

# --- 예약 관련 변수 ---
shutdown_scheduled = False
shutdown_time = None
shutdown_thread = None

# --- 기능 함수 ---

def shutdown_after():
    """'~분 후 종료' 기능"""
    global shutdown_scheduled, shutdown_time, shutdown_thread
    try:
        minutes = int(minutes_entry.get())
        if minutes <= 0:
            messagebox.showwarning("입력 오류", "0보다 큰 숫자를 입력하세요.")
            return

        seconds = minutes * 60
        # shutdown 명령어 실행 (Windows 기준)
        # /s: 종료, /f: 강제 종료, /t: 시간(초)
        os.system(f"shutdown /s /f /t {seconds}")

        shutdown_scheduled = True
        # 현재 시간에서 '분'을 더해 예약 시간 계산
        shutdown_time = time.time() + seconds
        update_status()
        messagebox.showinfo("예약 완료", f"{minutes}분 후에 컴퓨터가 종료됩니다.")

    except ValueError:
        messagebox.showwarning("입력 오류", "숫자만 입력해주세요.")
    except Exception as e:
        messagebox.showerror("오류", f"오류가 발생했습니다: {e}")

def shutdown_at():
    """'~시에 종료' 기능"""
    global shutdown_scheduled, shutdown_time, shutdown_thread
    try:
        hour = int(hour_combo.get())
        minute = int(minute_combo.get())

        now = time.localtime()
        target_time = time.mktime((now.tm_year, now.tm_mon, now.tm_mday, hour, minute, 0, 0, 0, -1))

        # 이미 지난 시간이라면 다음 날로 설정
        if target_time < time.time():
            target_time += 24 * 60 * 60 # 24시간(초) 추가

        delay_seconds = int(target_time - time.time())
        if delay_seconds <= 0:
             messagebox.showwarning("시간 오류", "이미 지난 시간입니다. 다음 날로 예약됩니다.")
             delay_seconds += 24 * 60 * 60

        os.system(f"shutdown /s /f /t {delay_seconds}")

        shutdown_scheduled = True
        shutdown_time = target_time
        update_status()
        messagebox.showinfo("예약 완료", f"오늘 {hour:02d}시 {minute:02d}분에 컴퓨터가 종료됩니다.")

    except ValueError:
        messagebox.showwarning("입력 오류", "시간을 올바르게 선택해주세요.")
    except Exception as e:
        messagebox.showerror("오류", f"오류가 발생했습니다: {e}")


def cancel_shutdown():
    """예약 취소 기능"""
    global shutdown_scheduled, shutdown_time
    # shutdown -a 명령어는 예약된 종료를 취소함 (Windows 기준)
    result = os.system("shutdown /a")

    if result == 0: # 명령어 성공 시
        shutdown_scheduled = False
        shutdown_time = None
        update_status()
        messagebox.showinfo("예약 취소", "컴퓨터 종료 예약이 취소되었습니다.")
    else: # 이미 예약이 없는 경우 등
        messagebox.showwarning("취소 실패", "취소할 종료 예약이 없거나, 권한이 부족합니다.")

def update_status():
    """현재 예약 상태를 업데이트하는 함수"""
    if shutdown_scheduled and shutdown_time:
        # unixtime을 사람이 읽기 쉬운 형태로 변환
        readable_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(shutdown_time))
        status_label.config(text=f"현재 예약: {readable_time}에 종료 예정", foreground="blue")
    else:
        status_label.config(text="현재 예약된 종료가 없습니다.", foreground="green")

# --- UI 생성 ---
window = tk.Tk()
window.title("컴퓨터 종료 예약")
window.geometry("380x250")
window.resizable(False, False)

# 스타일 설정
style = ttk.Style()
style.configure("TButton", padding=6, relief="flat", background="#ccc")
style.configure("TLabel", padding=5)
style.configure("TEntry", padding=5)


# --- 1. 분 후 종료 섹션 ---
after_frame = ttk.LabelFrame(window, text="~분 후 종료")
after_frame.pack(padx=10, pady=10, fill="x")

minutes_entry = ttk.Entry(after_frame, width=10)
minutes_entry.pack(side="left", padx=5, pady=5, expand=True)

minutes_label = ttk.Label(after_frame, text="분 후에 종료")
minutes_label.pack(side="left", padx=5)

shutdown_after_button = ttk.Button(after_frame, text="예약", command=shutdown_after)
shutdown_after_button.pack(side="right", padx=5, pady=5)


# --- 2. 특정 시간 종료 섹션 ---
at_frame = ttk.LabelFrame(window, text="~시에 종료")
at_frame.pack(padx=10, pady=5, fill="x")

# 시간 선택 (0-23시)
hours = [f"{h:02d}" for h in range(24)]
hour_combo = ttk.Combobox(at_frame, values=hours, width=5, state="readonly")
hour_combo.pack(side="left", padx=5, pady=5)
hour_combo.set(f"{time.localtime().tm_hour:02d}") # 현재 시간으로 기본 설정
hour_label = ttk.Label(at_frame, text="시")
hour_label.pack(side="left")

# 분 선택 (0-59분)
minutes = [f"{m:02d}" for m in range(60)]
minute_combo = ttk.Combobox(at_frame, values=minutes, width=5, state="readonly")
minute_combo.pack(side="left", padx=5, pady=5)
minute_combo.set(f"{time.localtime().tm_min:02d}") # 현재 분으로 기본 설정
minute_label = ttk.Label(at_frame, text="분")
minute_label.pack(side="left")

shutdown_at_button = ttk.Button(at_frame, text="예약", command=shutdown_at)
shutdown_at_button.pack(side="right", padx=5, pady=5)


# --- 3. 예약 취소 및 상태 확인 ---
bottom_frame = ttk.Frame(window)
bottom_frame.pack(padx=10, pady=10, fill="x")

cancel_button = ttk.Button(bottom_frame, text="모든 예약 취소", command=cancel_shutdown)
cancel_button.pack(side="left", expand=True, fill="x", padx=5)

status_label = ttk.Label(window, text="현재 예약된 종료가 없습니다.", foreground="green", anchor="center")
status_label.pack(pady=5, fill="x")

# 프로그램 시작 시 상태 업데이트
update_status()

window.mainloop()