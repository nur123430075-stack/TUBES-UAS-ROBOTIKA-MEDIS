import rclpy
from rclpy.node import Node
from std_msgs.msg import String

ZONA = {
    "1": "LOBI",
    "2": "IGD",
    "3": "FARMASI",
    "4": "PARKIR",
    "5": "SERVER/OKSIGEN",
}


class PosKeamananNode(Node):
    def __init__(self):
        super().__init__("pos_keamanan_node")
        self.pub = self.create_publisher(String, "/perintah_patroli", 10)

    def kirim(self, perintah):
        msg = String()
        msg.data = perintah
        self.pub.publish(msg)
        print(f"[POS] Terkirim -> {perintah}", flush=True)


def main():
    rclpy.init()
    node = PosKeamananNode()
    print("=== KONTROL POS KEAMANAN ===")
    print("M = Mulai Patroli Loop")
    print("J = Jeda (Standby)")
    print("D = DARURAT (Override ke zona 1-5)")
    print("P = Pulang ke POS")
    print("Q = Keluar")
    try:
        while rclpy.ok():
            cmd = input("\nPerintah [M/J/D/P/Q]: ").strip().upper()
            if cmd == "Q":
                break
            elif cmd == "M":
                node.kirim("MODE:PATROLI")
            elif cmd == "J":
                node.kirim("MODE:JEDA")
            elif cmd == "P":
                node.kirim("MODE:PULANG")
            elif cmd == "D":
                print("Pilih zona: 1=LOBI, 2=IGD, 3=FARMASI, 4=PARKIR, 5=SERVER/OKSIGEN")
                z = input("Nomor zona [1-5]: ").strip()
                nama = ZONA.get(z, "SERVER/OKSIGEN")
                node.kirim(f"DARURAT:{nama}")
            else:
                print("Perintah tidak dikenal. Gunakan M, J, D, P, atau Q.")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
