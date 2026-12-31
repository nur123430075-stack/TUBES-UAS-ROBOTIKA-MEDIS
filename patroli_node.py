import math
import threading
import tkinter as tk
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

TITIK = {
    "POS": (5.0, 5.0),
    "LOBI": (2.0, 2.0),
    "IGD": (8.0, 2.0),
    "FARMASI": (8.0, 8.0),
    "PARKIR": (2.0, 8.0),
    "SERVER/OKSIGEN": (5.0, 9.0),
}
RUTE_LOOP = ["LOBI", "IGD", "FARMASI", "PARKIR", "SERVER/OKSIGEN"]


class PatroliNode(Node):
    def __init__(self):
        super().__init__("patroli_node")
        self.sub = self.create_subscription(String, "/perintah_patroli", self.on_cmd, 10)
        self.pub_log = self.create_publisher(String, "/laporan_keamanan", 10)

        self.mode = "JEDA"
        self.target = "POS"
        self.idx = 0
        self.x = 5.0
        self.y = 5.0
        self.sudut = 0.0
        self.jejak = [(5.0, 5.0)]
        self.lock = threading.Lock()
        self.create_timer(0.1, self.step)

    def lapor(self, teks):
        msg = String()
        msg.data = teks
        self.pub_log.publish(msg)

    def on_cmd(self, msg):
        d = msg.data.strip()
        with self.lock:
            if d == "MODE:PATROLI":
                self.mode = "PATROLI"
                self.target = RUTE_LOOP[self.idx % len(RUTE_LOOP)]
                self.lapor(f"AMAN | Memulai patroli loop menuju {self.target}")
            elif d == "MODE:JEDA":
                self.mode = "JEDA"
                self.lapor(f"WASPADA | Patroli dijeda di posisi ({self.x:.1f}, {self.y:.1f})")
            elif d == "MODE:PULANG":
                self.mode = "PULANG"
                self.target = "POS"
                self.lapor("AMAN | Kembali ke POS")
            elif d.startswith("DARURAT:"):
                zona = d.split(":", 1)[1].strip()
                self.mode = "DARURAT"
                self.target = zona if zona in TITIK else "SERVER/OKSIGEN"
                self.lapor(f"WASPADA | OVERRIDE DARURAT! Meluncur ke {self.target}")

    def step(self):
        with self.lock:
            if self.mode == "JEDA":
                return
            tx, ty = TITIK[self.target]
            dx, dy = tx - self.x, ty - self.y
            jarak = math.hypot(dx, dy)

            if jarak < 0.30:
                if self.mode == "PATROLI":
                    self.lapor(f"AMAN | Cek pos {self.target} selesai (kondisi aman)")
                    self.idx = (self.idx + 1) % len(RUTE_LOOP)
                    self.target = RUTE_LOOP[self.idx]
                elif self.mode == "DARURAT":
                    self.lapor(f"WASPADA | Tiba di lokasi darurat {self.target}!")
                    self.mode = "JEDA"
                elif self.mode == "PULANG":
                    self.lapor("AMAN | Sudah tiba di POS (Standby)")
                    self.mode = "JEDA"
                return

            kecepatan = 0.28 if self.mode == "DARURAT" else 0.18
            self.sudut = math.atan2(dy, dx)
            self.x += (dx / jarak) * kecepatan
            self.y += (dy / jarak) * kecepatan
            self.jejak.append((self.x, self.y))
            if len(self.jejak) > 300:
                self.jejak = self.jejak[-300:]


def putar(px, py, sudut, cx, cy):
    c, s = math.cos(sudut), math.sin(sudut)
    return (cx + px * c - py * s, cy - (px * s + py * c))


def to_canvas(x, y, w=580, h=580):
    pad = 50
    return (pad + (x / 10.0) * (w - 2 * pad), h - (pad + (y / 10.0) * (h - 2 * pad)))


def main():
    rclpy.init()
    node = PatroliNode()
    threading.Thread(target=rclpy.spin, args=(node,), daemon=True).start()

    root = tk.Tk()
    root.title("Night Patrol Bot - Kura-Kura ROS2")
    W, H = 580, 580
    canvas = tk.Canvas(root, width=W, height=H, bg="#1e3a8a", highlightthickness=0)
    canvas.pack()

    def gambar():
        canvas.delete("all")
        with node.lock:
            mode, target = node.mode, node.target
            x, y, sudut = node.x, node.y, node.sudut
            jejak = list(node.jejak)

        # Jejak kura-kura
        if len(jejak) >= 2:
            pts = []
            for jx, jy in jejak:
                cx, cy = to_canvas(jx, jy, W, H)
                pts.extend([cx, cy])
            warna_jejak = "#f87171" if mode == "DARURAT" else "#a5f3fc"
            canvas.create_line(pts, fill=warna_jejak, width=3, smooth=True)

        # Titik pos rumah sakit
        for nama, (zx, zy) in TITIK.items():
            cx, cy = to_canvas(zx, zy, W, H)
            warna = "#ef4444" if (mode == "DARURAT" and nama == target) else "#fde047"
            canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill=warna, outline="#0f172a", width=2)
            canvas.create_text(cx, cy - 18, text=nama, fill="white", font=("Segoe UI", 9, "bold"))

        # Gambar kura-kura
        cx, cy = to_canvas(x, y, W, H)
        for lx, ly in [(12, 18), (12, -18), (-12, 18), (-12, -18)]:
            p1 = putar(lx - 7, ly - 5, sudut, cx, cy)
            p2 = putar(lx + 7, ly + 5, sudut, cx, cy)
            canvas.create_oval(min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1]),
                               fill="#4ade80", outline="#14532d", width=2)
        e1, e2, e3 = putar(-24, 0, sudut, cx, cy), putar(-38, 6, sudut, cx, cy), putar(-38, -6, sudut, cx, cy)
        canvas.create_polygon(e1, e2, e3, fill="#4ade80", outline="#14532d", width=2)
        k1, k2 = putar(22, -9, sudut, cx, cy), putar(38, 9, sudut, cx, cy)
        canvas.create_oval(min(k1[0], k2[0]), min(k1[1], k2[1]), max(k1[0], k2[0]), max(k1[1], k2[1]),
                           fill="#86efac", outline="#14532d", width=2)
        t1, t2 = putar(-24, -19, sudut, cx, cy), putar(24, 19, sudut, cx, cy)
        canvas.create_oval(min(t1[0], t2[0]), min(t1[1], t2[1]), max(t1[0], t2[0]), max(t1[1], t2[1]),
                           fill="#dc2626" if mode == "DARURAT" else "#16a34a", outline="#052e16", width=3)
        m1, m2 = putar(-9, -8, sudut, cx, cy), putar(9, 8, sudut, cx, cy)
        canvas.create_oval(min(m1[0], m2[0]), min(m1[1], m2[1]), max(m1[0], m2[0]), max(m1[1], m2[1]),
                           fill="#fecaca" if mode == "DARURAT" else "#bbf7d0", outline="#14532d", width=1)

        # Header status
        canvas.create_rectangle(10, 10, W - 10, 42, fill="#0f172a", outline="")
        canvas.create_text(20, 26, anchor="w", text=f"MODE: {mode}   |   TARGET: {target}",
                           fill="white", font=("Segoe UI", 10, "bold"))

        root.after(70, gambar)

    gambar()
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()