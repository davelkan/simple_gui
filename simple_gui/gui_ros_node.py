from rclpy.node import Node
import numpy as np

from more_msgs.msg import EstopStamped, RangefinderStamped, TelemetryStamped

from example_interfaces.msg import Int32
from example_interfaces.srv import AddTwoInts

from PyQt5 import QtGui


class MyGuiNode(Node):
    def __init__(self, ui):
        super().__init__("ros2_hmi_node")
        self.ui = ui

        # Define our GUI button callbacks here
        self.ui.btn_publisher_publish_rangefinder.clicked.connect(self.set_rangefinder_callback)

        # Connect the estop buttons
        self._estop_publisher = self.create_publisher(EstopStamped, "/estop", 10)
        self.ui.btn_publisher_deactivate_estop.clicked.connect(self.deactivate_estop)
        self.ui.btn_publisher_activate_estop.clicked.connect(self.activate_estop)

        # Connect the range finder publisher
        self._rangefinder_publisher = self.create_publisher(RangefinderStamped, "/rangefinder", 10)
        self._subscriber = self.create_subscription(
            TelemetryStamped, "/telemetry", self.subscriber_callback, 10
        )

        # # Define ROS 2 service servers and clients here
        # self.__add_two_ints_client = self.create_client(AddTwoInts, "add_two_ints")

        # # Define ROS 2 timers here
        # self._timer = self.create_timer(1.0, self.timer_callback)

        # # Define internal member variables
        # self._count = 0
        # self._robot_state = [0.0, 0.0, 0.0]  # Store the robot's state [x, y, theta]

        # Sanity check
        self.get_logger().info("Node set up properly.")

    def publish_estop_msg(self, estopped: bool) -> EstopStamped:
        msg = EstopStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "/rangebot"
        msg.estop_active = estopped
        self._estop_publisher.publish(msg)

    def activate_estop(self):
        self.publish_estop_msg(True)

    def deactivate_estop(self):
        self.publish_estop_msg(False)

    # Define the member functions here
    def set_rangefinder_callback(self):
        """
        This function is executed when we click the button
        on the GUI. So, this button should publish a message
        on the /chatter topic. This is what we will implement
        in the function body.
        """
        range_finder_distance = self.ui.spinBox_rangefinder_distance.value()
        msg = RangefinderStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "/range_bot"
        msg.distance = float(range_finder_distance)
        msg.snr = 0.0
        self._rangefinder_publisher.publish(msg)
        self.get_logger().info(f"[Publisher] I sent: {msg.distance}")

    def subscriber_callback(self, msg: TelemetryStamped):
        """
        The objective of this function is to set the text of the
        particular textLabel element when there is new data being
        received. Check the Qt documentation for more things you
        can do to display the data.
        """
        self.ui.lcdNumber_velocity.display(msg.velocity)
        self.ui.lcdNumber_vel_setpoint.display(msg.velocity_setpoint)
        self.ui.lcdNumber_rangefinder_distance.display(msg.rangefinder_distance)
        self.ui.label.setText(f"{msg.state.data}")
        checked = self.ui.radioButton_heartbeat.isChecked()
        self.ui.radioButton_heartbeat.setChecked(not checked)
        self.get_logger().info(f"heartbeat: {checked}")
        self.get_logger().info(f"[Subscriber] I heard: {msg}")

    # def timer_callback(self):
    #     """
    #     This timer will be used to update the information about the
    #     robot state. We will resort to publishing random numbers for
    #     the time being.

    #     TODO    Listen to the odometry topic and update the values
    #     accordingly.
    #     """
    #     self._robot_state[0] = np.random.random()
    #     self._robot_state[1] = np.random.random()
    #     self._robot_state[2] = np.random.random()

    #     self.ui.robot_state_x.setText(f"{self._robot_state[0]:.4f}")
    #     self.ui.robot_state_y.setText(f"{self._robot_state[1]:.4f}")
    #     self.ui.robot_state_theta.setText(f"{self._robot_state[2]:.4f}")

    #     self.ui.robot_map.plot_robot_pose(
    #         self._robot_state[0], self._robot_state[1], self._robot_state[2]
    #     )

    #     self.get_logger().info(
    #         f"Robot state: [x: {self._robot_state[0] :.4f}, y: {self._robot_state[1]:.4f}, theta: {self._robot_state[2]:.4f}]"
    #     )

    # def add_two_ints_client_callback(self):
    #     """
    #     Sends a request to the AddTwoInts service server
    #     with the values of the spin boxes defined in the
    #     GUI.

    #     NOTE This function sends a request and then exits.
    #     The received response is handled by a separate function.
    #     """

    #     # Create an empty request object
    #     request = AddTwoInts.Request()

    #     # Read the value of the spinbox and store it directly in the request field
    #     request.a = int(self.ui.spinBox_num_a.value())
    #     request.b = int(self.ui.spinBox_num_b.value())

    #     # Send the request via the service client, and store it in a future object
    #     future = self.__add_two_ints_client.call_async(request)

    #     # We add a callback function to be executed when the server returns a response
    #     future.add_done_callback(self.add_two_ints_client_response_callback)

    # def add_two_ints_client_response_callback(self, future):
    #     """
    #     When the service returns a response, we update the label
    #     to show the result.
    #     """
    #     response = future.result()
    #     self.get_logger().info(f"add_two_ints service returned response: {response.sum}")
    #     self.ui.label_result_add_two_ints.setText(f"{response.sum}")
