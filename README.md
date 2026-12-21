# FuelWise

เว็บแอปคำนวณค่าน้ำมันรถ พัฒนาด้วย Python และ Streamlit

## โครงสร้างโปรเจกต์

```text
FuelWise/
├── app.py
├── requirements.txt
└── README.md
```

## รันบนเครื่อง

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ด้วย Streamlit Community Cloud

1. สร้าง GitHub repository และอัปโหลดไฟล์ทั้ง 3 ไฟล์ไว้ที่ root
2. เข้า https://share.streamlit.io/ แล้วเชื่อม GitHub
3. เลือก repository และกำหนด Main file path เป็น `app.py`
4. กด Deploy

## ระบบที่มี

- ค้นหาต้นทางและปลายทางในประเทศไทย
- คลิกแผนที่เพื่อปักหมุดต้นทาง/ปลายทาง
- คำนวณเส้นทางขาไปและระยะทางถนนด้วย OSRM
- เลือกรุ่นรถและเติมอัตราสิ้นเปลืองจากรายการตัวอย่าง
- เลือกชนิดน้ำมันและแก้ไขราคาน้ำมันได้
- คำนวณค่าใช้จ่าย ปริมาณน้ำมัน และระยะทางรวม

หมายเหตุ: ระบบแผนที่และบริการค้นหา/เส้นทางต้องใช้อินเทอร์เน็ต และบริการสาธารณะอาจมีข้อจำกัดการใช้งาน
