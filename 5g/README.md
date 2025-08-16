# 5G NR Performance Analysis Project

## 📋 Tổng quan dự án

Dự án này thực hiện phân tích hiệu suất hệ thống thông tin di động 5G/4G kết hợp lý thuyết và thực hành, sử dụng NS-3 với module NR để mô phỏng và phân tích các chỉ số hiệu suất quan trọng.

## 🎯 Mục tiêu nghiên cứu

1. **Tổng throughput cell theo số UE (SU vs MU)**
2. **Throughput trung bình per-UE theo số UE**
3. **Biểu đồ so sánh giữa SU và MU**
4. **Jain's Fairness Index theo số UE**
5. **CDF throughput giữa các UE**
6. **NetAnim hiển thị kết nối gNB với UE thành công**

## 🏗️ Cấu trúc dự án

```
5g/
├── simulation/           # Mã nguồn mô phỏng NS-3
│   └── 5g_nr_simulation.cc
├── config/              # Cấu hình tham số
│   └── simulation_config.py
├── analysis/            # Phân tích dữ liệu và vẽ biểu đồ
│   └── data_analysis.py
├── results/             # Kết quả mô phỏng (tự động tạo)
├── run_simulation.py    # Script chạy mô phỏng tự động
├── requirements.txt     # Dependencies Python
└── README.md           # Hướng dẫn này
```

## 🚀 Cài đặt và thiết lập

### Yêu cầu hệ thống

- **NS-3**: Phiên bản 3.45 hoặc cao hơn
- **Python**: 3.8 hoặc cao hơn
- **Hệ điều hành**: Linux (Ubuntu 20.04+), macOS, Windows với WSL

### Bước 1: Cài đặt NS-3

```bash
# Clone NS-3 repository
git clone https://gitlab.com/nsnam/ns-3.git ns-3.45
cd ns-3.45

# Cài đặt dependencies
sudo apt-get update
sudo apt-get install build-essential libsqlite3-dev libboost-all-dev libssl-dev
sudo apt-get install python3-dev python3-pip python3-setuptools

# Build NS-3
./ns3 configure --enable-examples --enable-tests
./ns3 build
```

### Bước 2: Cài đặt Python dependencies

```bash
cd 5g
pip install -r requirements.txt
```

### Bước 3: Kiểm tra cài đặt

```bash
# Kiểm tra NS-3
cd ../ns-3.45
./ns3 --version

# Kiểm tra Python
cd ../5g
python3 -c "import pandas, matplotlib, seaborn; print('Dependencies OK')"
```

## 🎮 Sử dụng

### Chạy mô phỏng cơ bản

```bash
# Chạy tất cả scenarios
python3 run_simulation.py

# Chạy với cấu hình cụ thể
python3 run_simulation.py --config basic

# Chạy scenario cụ thể
python3 run_simulation.py --ues 10 --multi-user
```

### Phân tích kết quả

```bash
# Tạo tất cả biểu đồ
python3 analysis/data_analysis.py

# Hoặc sử dụng trong Python
python3 -c "
from analysis.data_analysis import NrDataAnalyzer
analyzer = NrDataAnalyzer()
analyzer.load_results()
analyzer.generate_all_plots()
"
```

## 📊 Các chỉ số hiệu suất

### 1. Total Throughput per Cell
- **Định nghĩa**: Tổng băng thông mà cell có thể cung cấp
- **Đơn vị**: Mbps
- **Ý nghĩa**: Đánh giá hiệu suất tổng thể của hệ thống

### 2. Average Throughput per UE
- **Định nghĩa**: Băng thông trung bình mỗi UE nhận được
- **Đơn vị**: Mbps
- **Ý nghĩa**: Đánh giá công bằng trong phân phối tài nguyên

### 3. Jain's Fairness Index
- **Công thức**: J = (Σxᵢ)² / (n × Σxᵢ²)
- **Phạm vi**: [0, 1] (1 = hoàn toàn công bằng)
- **Ý nghĩa**: Đo lường mức độ công bằng trong phân phối tài nguyên

### 4. CDF Throughput
- **Định nghĩa**: Hàm phân phối tích lũy của throughput
- **Ý nghĩa**: Phân tích phân phối hiệu suất giữa các UE

## 🔧 Cấu hình mô phỏng

### Tham số chính

```python
# Trong config/simulation_config.py
@dataclass
class SimulationConfig:
    simulation_time: float = 11.0      # Thời gian mô phỏng (giây)
    ue_counts: List[int] = [5, 10, 15, 20, 25]  # Số lượng UE
    channel_bandwidth: float = 100.0   # Băng thông kênh (MHz)
    carrier_frequency: float = 3.5     # Tần số sóng mang (GHz)
    packet_size: int = 1024            # Kích thước gói tin (bytes)
```

### Cấu hình scenarios

- **Basic**: 5, 10, 15 UEs (thời gian ngắn)
- **Comprehensive**: 5-30 UEs (thời gian trung bình)
- **Performance Test**: 10-50 UEs (thời gian dài)

## 📈 Kết quả và biểu đồ

### Biểu đồ được tạo tự động

1. **Total Throughput vs UEs**: So sánh SU vs MU
2. **Average Throughput per UE**: Phân tích hiệu suất cá nhân
3. **SU vs MU Comparison**: Biểu đồ cột so sánh
4. **Jain's Fairness Index**: Đánh giá công bằng
5. **CDF Throughput**: Phân phối hiệu suất

### Định dạng output

- **Text files**: Kết quả chi tiết từng scenario
- **CSV files**: Dữ liệu có cấu trúc để phân tích
- **PNG plots**: Biểu đồ chất lượng cao
- **NetAnim XML**: File animation cho NS-3

## 🐛 Xử lý sự cố

### Lỗi thường gặp

1. **NS-3 không tìm thấy**
   ```bash
   # Kiểm tra đường dẫn
   python3 run_simulation.py --ns3-dir /path/to/ns-3.45
   ```

2. **Build thất bại**
   ```bash
   # Kiểm tra dependencies
   cd ../ns-3.45
   ./ns3 configure --enable-examples
   ./ns3 build
   ```

3. **Python dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

### Debug mode

```bash
# Chạy với output chi tiết
python3 run_simulation.py --verbose

# Kiểm tra cấu hình
python3 config/simulation_config.py
```

## 📚 Tài liệu tham khảo

### NS-3 Documentation
- [NS-3 Manual](https://www.nsnam.org/docs/manual/html/)
- [NR Module](https://www.nsnam.org/docs/models/html/nr.html)
- [Tutorial](https://www.nsnam.org/docs/tutorial/html/)

### 5G NR Standards
- 3GPP TS 38.300: NR and NG-RAN Overall Description
- 3GPP TS 38.331: NR Radio Resource Control (RRC) Protocol
- 3GPP TS 38.321: NR Medium Access Control (MAC) Protocol

### Performance Metrics
- Jain's Fairness Index: [Wikipedia](https://en.wikipedia.org/wiki/Jain%27s_fairness_index)
- Throughput Analysis: [IEEE Papers](https://ieeexplore.ieee.org/)

## 🤝 Đóng góp

### Cách đóng góp

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request

### Guidelines

- Tuân thủ coding standards
- Thêm tests cho features mới
- Cập nhật documentation
- Sử dụng meaningful commit messages

## 📄 License

Dự án này được phát hành dưới giấy phép MIT. Xem file `LICENSE` để biết thêm chi tiết.

## 📞 Liên hệ

- **Tác giả**: [Tên của bạn]
- **Email**: [email@example.com]
- **GitHub**: [github.com/username]

---

## 🎉 Kết luận

Dự án này cung cấp một framework hoàn chỉnh để:
- Mô phỏng hệ thống 5G NR với NS-3
- Phân tích hiệu suất SU vs MU
- Tạo biểu đồ và báo cáo tự động
- So sánh các chỉ số hiệu suất quan trọng

Hãy bắt đầu với việc chạy mô phỏng cơ bản và khám phá các tính năng phân tích!
