"""
PHẦN 1: TÀI LIỆU KIẾN TRÚC HỆ THỐNG - RIKKEI SMART FACTORY IOT SIMULATOR

1. Tính trừu tượng (Abstract Base Class) & Đóng gói (Encapsulation):
- Lớp BaseDevice sử dụng abc.ABC để định hình bộ khung ép buộc nghiêm ngặt cho toàn bộ 
  các dòng thiết bị phân xưởng. Hai phương thức track_performance() và run_diagnostic() 
  bắt buộc các lớp con phải tự triển khai cụ thể theo đặc thù kỹ thuật.
- Thuộc tính số giờ vận hành __operating_hours được đóng gói ở mức độ private cao nhất 
  (Name Mangling) và chỉ cấp quyền đọc thông qua @property kết hợp setter kiểm soát, 
  ngăn chặn hoàn toàn rủi ro thao túng số liệu từ các tác vụ bên ngoài.

2. Đa kế thừa & Cơ chế định tuyến phương thức MRO (Method Resolution Order):
- Lớp lai cao cấp HybridSmartActuator đa kế thừa từ cả ProductionRobot và ThermalSensor.
- Thứ tự phân cấp MRO được cấu hình chính xác: 
  HybridSmartActuator -> ProductionRobot -> ThermalSensor -> BaseDevice -> object
- Kiến trúc này xử lý triệt để xung đột thuộc tính và phương thức trùng tên, đảm bảo 
  quy trình truy xuất và cấu trúc lưu trữ dữ liệu đa tầng vận hành mượt mà.

3. Tính đa hình (Polymorphism) & Nạp chồng toán tử (Operator Overloading):
- Toàn bộ tư duy rẽ nhánh if-else thủ công, rườm rà được loại bỏ hoàn toàn bằng cách 
  gọi đồng nhất một tên phương thức duy nhất (track_performance() và run_diagnostic()).
- Tái định nghĩa toán tử toán học (__add__) và so sánh (__lt__) trên đối tượng, cho 
  phép kỹ sư kiểm kê và tổng hợp số giờ tải hoặc lượng hóa dữ liệu hao mòn thiết bị 
  bằng các cú pháp toán học ngắn gọn.

4. Thiết kế lỏng lẻo (Loosely Coupled) qua Cơ chế Duck Typing:
- Hàm toàn cục export_telemetry_data(data_gateway, device_object) không sử dụng bất kỳ 
  lệnh kiểm tra kiểu dữ liệu thô (isinstance) nào đối với cổng kết nối. 
- Hàm chỉ quan tâm đối tượng truyền vào có hành vi process_stream(device) hay không, 
  giúp hệ thống sẵn sàng tích hợp thêm hàng trăm cổng dịch vụ của bên thứ ba về sau 
  mà không cần sửa đổi bất kỳ dòng mã nguồn gốc nào.
"""

import logging
from abc import ABC, abstractmethod

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code: str, device_name: str):
        self.device_code = device_code
        self._device_name = " ".join(device_name.strip().upper().split())
        self.__operating_hours = 0.0

    @property
    def device_name(self) -> str:
        return self._device_name

    @device_name.setter
    def device_name(self, value: str):
        self._device_name = " ".join(value.strip().upper().split())

    @property
    def operating_hours(self) -> float:
        return self.__operating_hours

    def add_operating_hours(self, hours: float):
        if hours < 0:
            raise ValueError()
        self.__operating_hours += hours

    @abstractmethod
    def track_performance(self) -> float:
        pass

    @abstractmethod
    def run_diagnostic(self) -> str:
        pass

    @staticmethod
    def validate_device_code(device_code: str) -> bool:
        if len(device_code) == 10 and device_code[0].isalpha():
            return True
        return False

    @classmethod
    def update_maintenance_cost(cls, new_cost: int):
        cls.base_maintenance_cost = new_cost

    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            return NotImplemented
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            return NotImplemented
        return self.operating_hours < other.operating_hours


class ProductionRobot(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self) -> float:
        if self.operating_hours == 0:
            return 0.0
        return round((self.completed_products / (self.operating_hours * 50)) * 100, 1)

    def run_diagnostic(self) -> str:
        if self.completed_products > 10000:
            return f"Cảnh báo bảo dưỡng: Sản lượng vượt quá định mức ({self.completed_products} sản phẩm)."
        return "Trạng thái thiết bị lý tưởng: Robot vận hành ổn định."


class ThermalSensor(BaseDevice):
    def __init__(self, device_code: str, device_name: str):
        super().__init__(device_code, device_name)
        self.current_temperature = 25.0
        self.safety_threshold = 80.0

    def track_performance(self) -> float:
        return round(abs(self.current_temperature - 25.0), 1)

    def run_diagnostic(self) -> str:
        if self.current_temperature > self.safety_threshold:
            return f"Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature} độ C / Ngưỡng an toàn: {self.safety_threshold} độ C)"
        return "Trạng thái thiết bị lý tưởng: Nhiệt độ phân xưởng an toàn."


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code: str, device_name: str):
        ProductionRobot.__init__(self, device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)

    def track_performance(self) -> float:
        robot_perf = ProductionRobot.track_performance(self)
        sensor_perf = ThermalSensor.track_performance(self)
        return round((robot_perf + sensor_perf) / 2, 1)

    def run_diagnostic(self) -> str:
        robot_diag = ProductionRobot.run_diagnostic(self)
        sensor_diag = ThermalSensor.run_diagnostic(self)
        if "Cảnh báo" in robot_diag or "Nguy hiểm" in sensor_diag:
            errors = []
            if "Cảnh báo" in robot_diag: errors.append(robot_diag)
            if "Nguy hiểm" in sensor_diag: errors.append(sensor_diag)
            return " | ".join(errors)
        return "Trạng thái thiết bị lý tưởng: Hệ thống truyền động lai hoạt động hoàn hảo."


class MQTTEngineGateway:
    def process_stream(self, device: BaseDevice):
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device.device_code} đã được đóng gói và xuất chuỗi luồng thành công.")


class ERPReportGateway:
    def process_stream(self, device: BaseDevice):
        print("[Hệ thống Quản trị ERP]: Kết nối cơ sở dữ liệu lõi doanh nghiệp...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Báo cáo phân tích hiệu suất thiết bị {device.device_code} đã được đồng bộ hóa thành công.")


def export_telemetry_data(data_gateway, device_object):
    if not hasattr(data_gateway, "process_stream") or not callable(getattr(data_gateway, "process_stream")):
        print("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")
        logging.error("Lỗi kiểu dữ liệu kết nối Duck Typing (ERR-IOT-05)")
        return
    data_gateway.process_stream(device_object)


def check_active_device(device):
    if device is None:
        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
        return False
    return True


def display_menu():
    print("\n===== Rikkei Smart Factory IoT Simulator =====")
    print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
    print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
    print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
    print("4. Thực thi quy trình tự chẩn đoán kỹ thuật")
    print("5. Cộng gộp thời gian tải & So sánh hao mòn")
    print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
    print("7. Thoát chương trình")
    print("==============================================")


def main():
    devices_list = []
    current_device = None

    mock_sensor = ThermalSensor("IOT0099999", "CẢM BIẾN NHIỆT LÒ NUNG")
    mock_sensor.add_operating_hours(250.0)
    devices_list.append(mock_sensor)

    while True:
        display_menu()
        choice = input("Chọn chức năng (1-7): ").strip()

        match choice:
            case "1":
                print("\n--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
                print("1. Production Robot (Robot sản xuất lắp ráp)")
                print("2. Thermal Sensor (Cảm biến nhiệt độ)")
                print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
                type_choice = input("Chọn phân loại thiết bị (1-3): ").strip()

                if type_choice not in ["1", "2", "3"]:
                    print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
                    continue

                code = input("Nhập mã thiết bị 10 ký tự: ").strip()
                if not BaseDevice.validate_device_code(code):
                    print("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
                    logging.warning(f"Đăng ký thiết bị thất bại do mã sai quy chuẩn: {code}")
                    continue

                name = input("Nhập tên thiết bị: ").strip()

                if type_choice == "1":
                    current_device = ProductionRobot(code, name)
                    print(f"[Thành công]: Đăng ký Robot sản xuất thành công!")
                elif type_choice == "2":
                    current_device = ThermalSensor(code, name)
                    print(f"[Thành công]: Đăng ký Cảm biến nhiệt độ thành công!")
                else:
                    current_device = HybridSmartActuator(code, name)
                    print(f"[Thành công]: Đăng ký Thiết bị truyền động lai thành công!")

                print(f"Tên thiết bị: {current_device.device_name}")
                devices_list.append(current_device)

            case "2":
                if not check_active_device(current_device): continue
                print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                print(f"Loại thiết bị: {current_device.__class__.__name__}")
                print(f"Nhà máy: {current_device.factory_name}")
                print(f"Mã thiết bị: {current_device.device_code}")
                print(f"Tên thiết bị: {current_device.device_name}")
                print(f"Số giờ vận hành: {current_device.operating_hours:.0f} giờ")

                if hasattr(current_device, "completed_products"):
                    print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
                if hasattr(current_device, "current_temperature"):
                    print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")

                mro_chain = " -> ".join([cls.__name__ for cls in current_device.__class__.__mro__])
                print(f"[Hệ thống MRO]: {mro_chain}")

            case "3":
                if not check_active_device(current_device): continue
                print("\n--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
                try:
                    hours = float(input("Nhập số giờ chạy mới phát sinh: "))
                    if hours <= 0:
                        raise ValueError()

                    current_device.add_operating_hours(hours)

                    if hasattr(current_device, "completed_products") and not isinstance(current_device, HybridSmartActuator):
                        products = int(input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: "))
                        if products < 0: raise ValueError()
                        current_device.completed_products += products
                    elif hasattr(current_device, "current_temperature") and not isinstance(current_device, HybridSmartActuator):
                        temp = float(input("Nhập số liệu nhiệt độ hiện tại ghi nhận: "))
                        current_device.current_temperature = temp
                    elif isinstance(current_device, HybridSmartActuator):
                        products = int(input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: "))
                        temp = float(input("Nhập số liệu nhiệt độ hiện tại ghi nhận: "))
                        if products < 0: raise ValueError()
                        current_device.completed_products += products
                        current_device.current_temperature = temp

                    print("[Thành công]: Đã cập nhật số liệu vận hành.")
                    print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours:.0f} giờ.")
                    
                    perf_name = "Chỉ số hiệu suất thiết bị tổng thể (OEE)" if isinstance(current_device, (ProductionRobot, HybridSmartActuator)) else "Biên độ dao động nhiệt độ phân xưởng"
                    print(f"{perf_name}: {current_device.track_performance()}%")

                except ValueError:
                    print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
                    logging.error("Lỗi nhập sai định dạng dữ liệu (ERR-IOT-03)")

            case "4":
                if not check_active_device(current_device): continue
                print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
                diag_result = current_device.run_diagnostic()
                if "Trạng thái thiết bị lý tưởng" in diag_result:
                    print(diag_result)
                else:
                    print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
                    print(f"Kết quả chẩn đoán: {diag_result}")
                print(f"Định mức chi phí bảo trì hệ thống dự kiến: {current_device.base_maintenance_cost:,} VND")

            case "5":
                if not check_active_device(current_device): continue
                print("\n--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                print(f"Thiết bị hiện tại (A): {current_device.device_code} (Số giờ chạy: {current_device.operating_hours:.0f} giờ)")
                print(f"Chọn mã thiết bị đối ứng (B) từ danh sách: {mock_sensor.device_code} ({mock_sensor.device_name} - Số giờ chạy: {mock_sensor.operating_hours:.0f} giờ)")
                
                target_code = input("Xác nhận nhập lại mã thiết bị đối ứng để tiến hành phép toán: ").strip().upper()
                
                if target_code != mock_sensor.device_code:
                    print("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
                    logging.error("Xung đột toán tử Overloading dữ liệu (ERR-IOT-04)")
                    continue

                if current_device < mock_sensor:
                    print("[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B.")
                else:
                    print("[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A LỚN HƠN hoặc BẰNG thiết bị B.")

                total_load = current_device + mock_sensor
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_load:.0f} giờ.")

            case "6":
                if not check_active_device(current_device): continue
                print("\n--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                gateway_choice = input("Chọn cổng kết nối ngoại vi (1-2): ").strip()

                if gateway_choice == "1":
                    gateway = MQTTEngineGateway()
                elif gateway_choice == "2":
                    gateway = ERPReportGateway()
                else:
                    print("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")
                    continue

                export_telemetry_data(gateway, current_device)

            case "7":
                print("Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
                break

            case _:
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")


if __name__ == "__main__":
    main()