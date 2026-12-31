from datetime import datetime
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class LogKeamananNode(Node):
    def __init__(self):
        super().__init__("log_keamanan_node")
        self.create_subscription(String, "/laporan_keamanan", self.on_log, 10)
        print("=== MONITOR LOG KEAMANAN REAL-TIME ===")
        print("Menunggu laporan dari patroli_node...\n", flush=True)

    def on_log(self, msg):
        waktu = datetime.now().strftime("%H:%M:%S")
        print(f"[{waktu}] {msg.data}", flush=True)


def main():
    rclpy.init()
    node = LogKeamananNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()