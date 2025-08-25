#!/usr/bin/env python3
from opcua import Client
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16, Float32, String

OPCUA_ENDPOINT = "opc.tcp://192.168.1.1:4840"

# Siemens tarafındaki NodeId’ler (örnek format)
STATUS_NODEID  = 'ns=3;s="ROS2_COMM"."STATUS"'
MODE_NODEID    = 'ns=3;s="ROS2_COMM"."MODE"'
COMMAND_NODEID = 'ns=3;s="ROS2_COMM"."COMMAND"'
SPEED_NODEID   = 'ns=3;s="ROS2_COMM"."SPEED"'

class OpcUaReaderNode(Node):
    def __init__(self):
        super().__init__('opcua_reader_ros2comm')

        # ROS publishers
        self.pub_status  = self.create_publisher(Int16,  '/ros2_comm/status', 10)
        self.pub_mode    = self.create_publisher(Int16,  '/ros2_comm/mode', 10)
        self.pub_command = self.create_publisher(Int16,  '/ros2_comm/command', 10)
        self.pub_speed   = self.create_publisher(Int16,'/ros2_comm/speed', 10)

        # Timer: 0.5 sn’de bir oku
        self.timer = self.create_timer(0.5, self.read_and_publish)

        # OPC UA client
        self.client = Client(OPCUA_ENDPOINT)
        self.client.connect()
        self.get_logger().info(f"OPC UA bağlı: {OPCUA_ENDPOINT}")

        # Node’ları al
        self.node_status  = self.client.get_node(STATUS_NODEID)
        self.node_mode    = self.client.get_node(MODE_NODEID)
        self.node_command = self.client.get_node(COMMAND_NODEID)
        self.node_speed   = self.client.get_node(SPEED_NODEID)

    def read_and_publish(self):
        try:
            # STATUS
            val_status = int(self.node_status.get_value())
            msg_status = Int16()
            msg_status.data = val_status
            self.pub_status.publish(msg_status)

            # MODE
            val_mode = int(self.node_mode.get_value())
            msg_mode = Int16()
            msg_mode.data = val_mode
            self.pub_mode.publish(msg_mode)

            # COMMAND
            val_command = int(self.node_command.get_value())
            msg_command = Int16()
            msg_command.data = val_command
            self.pub_command.publish(msg_command)

            # SPEED
            val_speed = int(self.node_speed.get_value())
            msg_speed = Int16()
            msg_speed.data = val_speed
            self.pub_speed.publish(msg_speed)

            self.get_logger().info(
                f"STATUS={val_status}, MODE={val_mode}, COMMAND={val_command}, SPEED={val_speed}"
            )

        except Exception as e:
            self.get_logger().warn(f"OPC UA okuma hatası: {e}")

    def destroy_node(self):
        try:
            self.client.disconnect()
        except:
            pass
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = OpcUaReaderNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
