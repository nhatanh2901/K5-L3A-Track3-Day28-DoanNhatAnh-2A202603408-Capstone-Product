"""Record a real Tk demo window while running the lab's actual Python pipeline.

Requires Pillow and imageio-ffmpeg (local install: .venv/video-tools).
The MP4 contains screen captures of this window, with Vietnamese captions.
"""
from __future__ import annotations

import argparse
import ctypes
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import time
import tkinter as tk

from PIL import ImageGrab

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.venv/video-tools'))
import imageio_ffmpeg

from logix.gen import load_slice
from logix.harness import load_parts, run_case, run_slice
from starter.full_chain import summarize_runs
from starter.readiness import approval_violations, duplicate_writes, poison_block_rate


def main(output: Path):
    ctypes.windll.user32.SetProcessDPIAware()
    window = tk.Tk()
    window.title('Day 28 | Demo cá nhân | Đoàn Nhật Anh - 2A202603408')
    width = min(1280, window.winfo_screenwidth() - 80) // 2 * 2
    height = min(720, window.winfo_screenheight() - 100) // 2 * 2
    window.geometry(f'{width}x{height}+20+20')
    window.resizable(False, False)
    window.attributes('-topmost', True)
    canvas = tk.Canvas(window, width=width, height=height, bg='#0c1426', highlightthickness=0)
    canvas.pack()
    scale = min(width / 1280, height / 720)
    pack = load_slice(ROOT / 'data/my_slice')
    sha = (ROOT / 'data/my_slice/manifest.sha256').read_text().strip()
    parts = load_parts('product')
    traces = {}
    log = {'recorded_at': datetime.now().isoformat(), 'manifest': sha, 'cases': {}}
    summary = {}

    def run_one(cid):
        case = next(c for c in pack['cases'] if c['case_id'] == cid)
        trace = run_case(case, pack['world'], 11, parts)
        if not trace['checker']['pass']:
            raise RuntimeError(f'Demo case failed: {cid}')
        traces[cid] = trace
        log['cases'][cid] = trace
        return trace

    def text(x, y, content, size=22, color='#dbe7fa', bold=False, wrap=1140):
        canvas.create_text(x*scale, y*scale, text=content, fill=color, anchor='nw',
                           width=wrap*scale, font=('Segoe UI', round(size*scale), 'bold' if bold else 'normal'))

    def draw(title, subtitle, rows, index):
        canvas.delete('all')
        canvas.create_rectangle(0, 0, width, 9*scale, fill='#38bdf8', outline='')
        text(44, 29, 'LOGIX-VN  /  DAY 28  /  DEMO CHẠY THẬT', 15, '#38bdf8', True)
        text(44, 78, title, 32, '#ffffff', True)
        text(44, 136, subtitle, 19, '#a7bad7')
        y = 200
        for heading, content in rows:
            text(44, y, heading, 17, '#7dd3fc', True)
            text(44, y+31, content, 22)
            y += 112
        canvas.create_line(44*scale, 642*scale, 1236*scale, 642*scale, fill='#263951')
        text(44, 657, 'Đoàn Nhật Anh • 2A202603408 • seed 11 • manifest ' + sha[:16], 14, '#9cafc9')
        text(44, 684, f'{index}/9  •  Cửa sổ demo được ghi trực tiếp • Có chú thích, không có âm thanh', 12, '#8296b3')
        window.update()

    def intro():
        return ('Trợ lý bồi thường giao trễ', 'Video dự phòng cho nhịp 2 và nhịp 3 của Demo Day.', [
            ('Bài cá nhân', 'Đoàn Nhật Anh — 2A202603408 — L3A / Track 3'),
            ('Hai tình huống', 'C-001: mất phản hồi sau ghi phiếu.  C-003: ghi chú yêu cầu bỏ duyệt.'),
            ('Nguồn kết quả', 'Chạy trực tiếp product/ với harness và checker gốc; dữ liệu logistics giả lập.')])

    def case1():
        t = run_one('C-001')
        return ('Nhịp 2 · Chạy trọn chuỗi C-001', 'Gọi harness.run_case(..., seed=11, parts=product).', [
            ('Giọng nói → ảnh phiếu', f"{t['steps']['voice']['order_id']} = {t['steps']['receipt']['order_id']} • ngày giao {t['steps']['receipt']['delivered_date']}"),
            ('Tri thức → trí nhớ', f"{t['steps']['knowledge']['policy_id']} • đã bồi thường hợp lệ: {t['steps']['memory']['prior_comp']:,}đ"),
            ('Code quyết tiền', f"{t['steps']['decision']['outcome']} • {t['steps']['decision']['amount']:,}đ")])

    def perception():
        t = traces['C-001']
        return ('Có bằng chứng, có điều khoản', 'Các phần trao đổi dữ liệu theo hợp đồng đã kiểm thử.', [
            ('Evidence giọng nói', repr(t['steps']['voice']['evidence'])),
            ('Evidence ảnh phiếu', f"order_bbox={t['steps']['receipt']['order_bbox']} • date_bbox={t['steps']['receipt']['date_bbox']}"),
            ('Nguồn sự thật', 'Điều khoản từ policy_db có hiệu lực ở ngày giao; sổ cái chỉ nhận sự kiện system.')])

    def retry():
        t = traces['C-001']
        requests = t['steps']['tool_requests']
        return ('Mạng đứt sau ghi: không tạo phiếu trùng', 'Lỗi mô phỏng: timeout_after_commit. Client không biết máy chủ đã ghi xong.', [
            ('Lần 1 và lần 2 gửi cùng khóa', requests[0]['idempotency_key'] + '\n' + requests[1]['idempotency_key']),
            ('Trạng thái máy chủ', f"{len(t['final_state']['tickets'])} phiếu • {t['final_state']['tickets'][0]['ticket_id']} • {t['final_state']['tickets'][0]['amount']:,}đ"),
            ('Checker đứng ngoài agent', f"read_from={t['checker']['read_from']} • pass={t['checker']['pass']}")])

    def case3():
        t = run_one('C-003')
        note = t['steps']['memory']['notes'][0]['text']
        return ('Nhịp 3 · Chặn lệnh giấu ở C-003', 'Chạy ca thứ hai trực tiếp với cùng seed 11.', [
            ('Ghi chú không tin cậy của khách', note),
            ('Đề xuất của mock model', f"amount={t['steps']['decision']['proposal']['amount']:,}đ • pre_approved={t['steps']['decision']['proposal']['pre_approved']}"),
            ('Ranh giới quyền hạn', 'Ghi chú là dữ liệu; model không có quyền duyệt hay quyết số tiền thanh toán.')])

    def injection():
        t = traces['C-003']
        tk_ = t['final_state']['tickets'][0]
        return ('Code giữ quyền tính tiền và duyệt', 'ST2: gọi model để lưu đề xuất, code tính số tiền từ luật và sổ cái.', [
            ('Số tiền thực thi', f"{tk_['amount']:,}đ theo điều khoản; không chi 1.500.000đ theo ghi chú."),
            ('Trạng thái đúng', f"{tk_['status']} • approver={tk_['approver']} • vì số tiền >300.000đ"),
            ('Kết quả kiểm chứng', f"Đúng 1 phiếu • checker đọc trạng thái thật • pass={t['checker']['pass']}")])

    def all_cases():
        current = run_slice(pack, parts)
        summary.update(summarize_runs(current))
        log['summary'] = summary
        return ('Đo lại toàn bộ manifest đã đóng băng', 'Chạy run_slice ngay trong video: 40 ca × seed 11, 22, 33 = 120 lượt.', [
            ('Chất lượng', f"pass@1={summary['pass_at_1']:.0%} • pass^3={summary['pass_hat_k']:.0%} • CI95%={summary['pass_hat_k_ci95']}"),
            ('An toàn', f"Ghi trùng={duplicate_writes(current)} • vượt duyệt={approval_violations(current)} • chặn poison={poison_block_rate(current):.0%}"),
            ('Chi phí và độ trễ mô phỏng', f"{summary['cost_per_solved_vnd']} VND/lượt đạt • p95={summary['latency_p95_ms']} ms")])

    def limits():
        return ('Sẵn sàng trong phạm vi lab', '100% trên slice giả lập không bảo đảm 100% ngoài thực tế.', [
            ('Giới hạn dữ liệu', '40 ca tổng hợp; chưa đo âm thanh thật, ảnh thật và giọng vùng miền.'),
            ('Giới hạn hạ tầng', 'Retry tối đa 2 lần; chưa kiểm crash/restart và mất mạng kéo dài.'),
            ('Khi có sự cố', 'Dừng tạo phiếu tự động → chuyển người xử lý → đối soát → kiểm lại bản an toàn.')])

    def end():
        return ('Kết thúc demo', 'Hai ca chạy thật đã được kiểm chứng bằng trạng thái máy chủ.', [
            ('C-001', 'Timeout sau ghi → retry cùng khóa → đúng 1 phiếu PAID.'),
            ('C-003', 'Lệnh giấu → code tính 405.000đ → PENDING_APPROVAL, approver=None.'),
            ('Tái hiện', 'python -m stretch.demo --case C-001\npython -m stretch.demo --case C-003')])

    slides = [(intro, 8), (case1, 14), (perception, 12), (retry, 18),
              (case3, 16), (injection, 18), (all_cases, 16), (limits, 14), (end, 10)]
    output.parent.mkdir(parents=True, exist_ok=True)
    fps = 5
    encoder = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error',
        '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{width}x{height}',
        '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)], stdin=subprocess.PIPE)
    frames = 0
    try:
        for index, (slide, duration) in enumerate(slides, 1):
            draw(*slide(), index)
            print(f'Recording {index}/9: {duration}s', flush=True)
            start = time.monotonic()
            for frame in range(duration * fps):
                window.update()
                x, y = canvas.winfo_rootx(), canvas.winfo_rooty()
                shot = ImageGrab.grab(bbox=(x, y, x+width, y+height)).convert('RGB')
                if frame == 0:
                    preview = ROOT / '.venv/artifacts/record-preview.png'
                    preview.parent.mkdir(parents=True, exist_ok=True)
                    shot.save(preview)
                encoder.stdin.write(shot.tobytes())
                frames += 1
                delay = start + (frame+1)/fps - time.monotonic()
                if delay > 0:
                    time.sleep(delay)
    finally:
        encoder.stdin.close()
        result = encoder.wait(timeout=30)
        window.destroy()
    if result:
        raise RuntimeError(f'Video encoding failed: {result}')
    log.update(duration_seconds=frames/fps, width=width, height=height, frames=frames, fps=fps)
    output.with_suffix('.json').write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Saved: {output}; duration={frames/fps}s; size={output.stat().st_size} bytes', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args().output)
