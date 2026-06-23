
def check_space(prompt):
    while True:
        value = input(prompt)
        if len(value.strip()) == 0:
            print("Dữ liệu đầu vào không được để trống!")
        else:
            return value

def check_num_in_string(prompt):
    while True:
        value = check_space(prompt).strip()
        has_num = False
        for char in value:
            if char.isdigit():
                has_num = True
                break
        if has_num:
            print("Dữ liệu đầu vào không được chứa số!")
        else:
            return value

def change_into_float(prompt):
    while True:
        try:
            value = float(check_space(prompt))
            if value <= 0:
                print("Dữ liệu đầu vào phải lớn hơn 0!")
            else:
                return value
        except ValueError:
            print("Dữ liệu đầu vào không hợp lệ (Phải là số)!")

def check_distance(prompt):
    while True:
        try:
            value = int(check_space(prompt))
            if value < 1 or value > 5000:
                print("Khoảng cách phải nằm trong khoảng từ 1 đến 5000 Km!")
            else:
                return value
        except ValueError:
            print("Dữ liệu đầu vào không được chứa ký tự và phải là số nguyên!")


class DeliveryOrder:
    def __init__(self, order_id, receiver_name, base_fee, distance, surcharge):
        self.__order_id = order_id
        self.__receiver_name = receiver_name
        self.__base_fee = base_fee
        self.__distance = distance
        self.__surcharge = surcharge
        self.__total_delivery_cost = 0
        self.__delivery_status = "" 
        self.__update_dependent_attributes()

    @property
    def order_id(self):
        return self.__order_id

    @property
    def receiver_name(self):
        return self.__receiver_name

    @property
    def base_fee(self):
        return self.__base_fee
    
    @base_fee.setter
    def base_fee(self, value):
        self.__base_fee = value
        self.__update_dependent_attributes() 

    @property
    def distance(self):
        return self.__distance
    
    @distance.setter
    def distance(self, value):
        self.__distance = value
        self.__update_dependent_attributes() 
    @property
    def surcharge(self):
        return self.__surcharge
    
    @surcharge.setter
    def surcharge(self, value):
        self.__surcharge = value
        self.__update_dependent_attributes() 
    @property
    def total_delivery_cost(self):
        return self.__total_delivery_cost

    @property
    def delivery_status(self):
        return self.__delivery_status
    def __calculate_total_cost(self):
        self.__total_delivery_cost = (self.__base_fee * self.__distance) + self.__surcharge

    def __classify_delivery_status(self):
        cost = self.__total_delivery_cost
        if cost < 100000:
            self.__delivery_status = "Đơn hàng Tiêu chuẩn (Nội thành)"
        elif 100000 <= cost < 300000:
            self.__delivery_status = "Đơn hàng Cận tỉnh"
        elif 300000 <= cost < 600000:
            self.__delivery_status = "Đơn hàng Đường dài (Cần giám sát)"
        else:
            self.__delivery_status = "Đơn hàng Đặc biệt (Ưu tiên cao - Rủi ro cao)"
    def __update_dependent_attributes(self):
        """Hàm nội bộ đồng bộ việc tính toán"""
        self.__calculate_total_cost()
        self.__classify_delivery_status()


class OrderManager:
    def __init__(self):
        self.__orders: list[DeliveryOrder] = []

    def show_all_orders(self):
        if len(self.__orders) == 0:
            print("Hiện chưa có đơn hàng nào.")
        else:
            print("=== DANH SÁCH ĐƠN HÀNG ===")
            for o in self.__orders:
                print(f"{o.order_id} | Tên người nhận: {o.receiver_name:<15} | Cước phí nền: {o.base_fee:,.1f} VND | Khoảng cách: {o.distance} Km | Phụ phí: {o.surcharge:,.1f} VND | Chi phí vận chuyển: {o.total_delivery_cost:,.1f} VND | Trạng thái: {o.delivery_status}")

    def add_order(self):
        list_id = [o.order_id for o in self.__orders]
        while True:
            new_id = check_space("Nhập ID đơn hàng mới: ").strip().upper()
            if new_id in list_id:
                print("ID đơn hàng đã tồn tại!")
            else:
                break
        name_receiver = check_num_in_string("Nhập tên người nhận: ")
        base_fee = change_into_float("Nhập cước phí nền: ")
        distance_input = check_distance("Nhập khoảng cách: ")
        surcharge_input = change_into_float("Nhập phụ phí: ")
        new_order = DeliveryOrder(new_id, name_receiver.strip().title(), base_fee, distance_input, surcharge_input)
        self.__orders.append(new_order)
        print("Thêm đơn hàng thành công!")

    def update_order(self):
        if len(self.__orders) == 0:
            print("Hiện chưa có đơn hàng nào.")
        else:
            found = False
            id_update = check_space("Nhập mã cần sửa: ").strip().upper()
            for o in self.__orders:
                if id_update == o.order_id:
                    found = True
                    # Nhập dữ liệu mới trực tiếp thông qua các Setter
                    o.base_fee = change_into_float("Nhập cước phí mới: ")
                    o.distance = check_distance("Nhập khoảng cách mới: ")
                    o.surcharge = change_into_float("Nhập phụ phí mới: ")
                    # Lưu ý: Các thuộc tính phụ thuộc tự động cập nhật nhờ cơ chế logic cài trong Setter!
                    print("Cập nhật đơn hàng thành công!")
                    break
            if not found:
                print("Không tìm thấy đơn hàng!")
    def delete_order(self):
        if len(self.__orders) == 0:
            print("Hiện chưa có đơn hàng nào.")
        else:
            found = False
            del_id = check_space("Nhập mã cần xóa: ").strip().upper()
            for o in self.__orders:
                if del_id == o.order_id:
                    found = True
                    confirm = input("Bạn có chắc muốn xóa vận đơn này khỏi hệ thống không? (Y/N): ").strip().upper()
                    if confirm == 'Y':
                        self.__orders.remove(o)
                        print("Xóa đơn hàng thành công!")
                    else:
                        print("Đã hủy thao tác xóa.")
                    break
            if not found:
                print("Không tìm thấy đơn hàng!")

    def search_by_receiver(self):
        if len(self.__orders) == 0:
            print("Hiện chưa có đơn hàng nào.")
        else:
            found = False
            name_find = check_space("Nhập tên người nhận cần tìm: ").strip().upper()
            for o in self.__orders:
                if name_find in o.receiver_name.upper():
                    found = True
                    print(f"{o.order_id} | Tên người nhận: {o.receiver_name:<15} | Cước phí nền: {o.base_fee:,.1f} VND | Khoảng cách: {o.distance} Km | Phụ phí: {o.surcharge:,.1f} VND | Chi phí vận chuyển: {o.total_delivery_cost:,.1f} VND | Trạng thái: {o.delivery_status}")
            if not found:
                print("Không tìm thấy người nhận!")
def main():
    order_manager = OrderManager()
    while True:
        print(""" 
================ MENU ================
1. Hiển thị danh sách vận đơn trong hệ thống
2. Nhập vận đơn mới
3. Cập nhật thông tin vận đơn
4. Xóa vận đơn khỏi hệ thống
5. Tìm kiếm vận đơn theo tên người nhận
6. Thoát
=====================================""")
        choice = input("Nhập lựa chọn của bạn: ").strip()
        match choice:
            case "1":
                order_manager.show_all_orders()
            case "2":
                order_manager.add_order()
            case "3":
                order_manager.update_order()
            case "4":
                order_manager.delete_order()
            case "5":
                order_manager.search_by_receiver()
            case "6":
                print("Cảm ơn bạn đã sử dụng hệ thống quản lý vận đơn!")
                break
            case _:
                print("Lựa chọn không hợp lệ!")

if __name__ == "__main__":
    main()