import math
import requests
import streamlit as st
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="FuelWise | คำนวณค่าน้ำมัน", page_icon="⛽", layout="wide")

VEHICLES = {
    "Honda Wave 110i": 55, "Honda Wave 125i": 50, "Honda Super Cub": 60,
    "Honda Scoopy": 50, "Honda Click 125i": 46, "Honda Click 160": 45,
    "Honda PCX 160": 40, "Honda ADV 160": 40, "Yamaha Finn": 55,
    "Yamaha Grand Filano Hybrid": 50, "Yamaha Fazzio Hybrid": 48,
    "Yamaha NMAX 155": 38, "Yamaha Aerox 155": 40, "Suzuki Smash 115": 55,
    "Toyota Yaris Ativ": 23, "Toyota Yaris": 23, "Toyota Vios": 17,
    "Toyota Corolla Altis Hybrid": 25, "Honda City": 20, "Honda City e:HEV": 27,
    "Honda Civic": 16, "Mitsubishi Mirage": 23, "Nissan Almera": 20,
    "Isuzu D-Max 1.9": 15,
}
FUEL_PRICES = {"Gasohol 95": 38.00, "Gasohol 91": 37.50, "E20": 35.00,
               "E85": 33.00, "Benzine 95": 46.00, "Diesel B7": 32.00}

st.markdown("""
<style>
.stApp {background:#f3f6fb;color:#182338}
.block-container {max-width:1180px;padding-top:1.5rem}
.hero {background:linear-gradient(120deg,#0d1728,#1c3760);padding:22px 26px;border-radius:16px;color:white;margin-bottom:18px}
.hero h1 {margin:0;font-size:30px;color:white}.hero p {margin:5px 0 0;color:#c5d4eb}
.panel {background:white;border:1px solid #e5eaf2;border-radius:15px;padding:18px;margin-bottom:15px}
.metric {background:#f5f8fd;border-radius:12px;padding:14px}
div.stButton>button {border-radius:9px;font-weight:600}
</style>
<div class="hero"><h1>⛽ FuelWise</h1><p>วางแผนเส้นทาง • คำนวณค่าน้ำมันจากระยะทางจริง</p></div>
""", unsafe_allow_html=True)
st.write("ค้นหาสถานที่หรือคลิกบนแผนที่เพื่อกำหนดต้นทางและปลายทาง จากนั้นคำนวณค่าใช้จ่ายตามรุ่นรถและชนิดน้ำมัน")

for key, default in [("origin", None), ("destination", None), ("route_km", None), ("duration_min", None), ("route_coords", None), ("map_center", [13.7563,100.5018]), ("map_zoom", 6), ("last_map_click", None)]:
    if key not in st.session_state: st.session_state[key] = default

left, right = st.columns([1.15, .85], gap="large")
with left:
    st.markdown("### 1. กำหนดเส้นทาง")
    c1, c2 = st.columns(2)
    with c1:
        origin_query = st.text_input("ต้นทาง", placeholder="เช่น วิทยาลัยเทคนิคตรัง", key="origin_query")
        if st.button("ค้นหาต้นทาง", use_container_width=True):
            try:
                data = requests.get("https://nominatim.openstreetmap.org/search", params={"format":"jsonv2","limit":5,"countrycodes":"th","q":origin_query}, headers={"User-Agent":"FuelWiseStudentProject/1.0","Accept-Language":"th"}, timeout=15).json()
                if data:
                    st.session_state.origin = {"lat":float(data[0]["lat"]),"lon":float(data[0]["lon"]),"label":data[0]["display_name"]}
                    st.session_state.map_center=[float(data[0]["lat"]),float(data[0]["lon"])]; st.session_state.map_zoom=14
                    st.rerun()
                else: st.warning("ไม่พบสถานที่ต้นทาง ลองพิมพ์ชื่อให้ละเอียดขึ้น")
            except requests.RequestException as e: st.error(f"ค้นหาสถานที่ไม่สำเร็จ: {e}")
    with c2:
        dest_query = st.text_input("ปลายทาง", placeholder="เช่น สถานีรถไฟตรัง", key="dest_query")
        if st.button("ค้นหาปลายทาง", use_container_width=True):
            try:
                data = requests.get("https://nominatim.openstreetmap.org/search", params={"format":"jsonv2","limit":5,"countrycodes":"th","q":dest_query}, headers={"User-Agent":"FuelWiseStudentProject/1.0","Accept-Language":"th"}, timeout=15).json()
                if data:
                    st.session_state.destination = {"lat":float(data[0]["lat"]),"lon":float(data[0]["lon"]),"label":data[0]["display_name"]}
                    st.session_state.map_center=[float(data[0]["lat"]),float(data[0]["lon"])]; st.session_state.map_zoom=14
                    st.rerun()
                else: st.warning("ไม่พบสถานที่ปลายทาง ลองพิมพ์ชื่อให้ละเอียดขึ้น")
            except requests.RequestException as e: st.error(f"ค้นหาสถานที่ไม่สำเร็จ: {e}")

    st.caption("หรือคลิกบนแผนที่เพื่อปักหมุด: คลิกครั้งแรกเป็นต้นทาง คลิกครั้งถัดไปเป็นปลายทาง")
    m = folium.Map(location=st.session_state.map_center, zoom_start=st.session_state.map_zoom, control_scale=True, tiles="OpenStreetMap")
    if st.session_state.origin:
        p=st.session_state.origin; folium.Marker([p['lat'],p['lon']],tooltip="ต้นทาง",popup=p['label'],icon=folium.Icon(color="green",icon="play")).add_to(m)
    if st.session_state.destination:
        p=st.session_state.destination; folium.Marker([p['lat'],p['lon']],tooltip="ปลายทาง",popup=p['label'],icon=folium.Icon(color="red",icon="flag")).add_to(m)
    if st.session_state.route_coords:
        folium.PolyLine(st.session_state.route_coords,color="#2563eb",weight=5,opacity=.85,tooltip="เส้นทางขาไป").add_to(m)
    map_data=st_folium(m,height=410,width=None,key="fuelwise_map")
    clicked=map_data.get("last_clicked") if map_data else None
    if clicked:
        click_key=(round(clicked["lat"],6),round(clicked["lng"],6))
        if click_key != st.session_state.last_map_click:
            st.session_state.last_map_click=click_key
            point={"lat":clicked["lat"],"lon":clicked["lng"],"label":f"พิกัด {clicked['lat']:.5f}, {clicked['lng']:.5f}"}
            if st.session_state.origin is None: st.session_state.origin=point
            elif st.session_state.destination is None: st.session_state.destination=point
            else: st.session_state.origin=st.session_state.destination; st.session_state.destination=point
            st.session_state.route_km=None; st.session_state.route_coords=None
            st.rerun()
    a,b=st.columns(2)
    with a:
        if st.button("คำนวณเส้นทางขาไป", type="primary", use_container_width=True, disabled=not(st.session_state.origin and st.session_state.destination)):
            try:
                o=st.session_state.origin; d=st.session_state.destination
                url=f"https://router.project-osrm.org/route/v1/driving/{o['lon']},{o['lat']};{d['lon']},{d['lat']}"
                result=requests.get(url,params={"overview":"full","geometries":"geojson","steps":"false"},timeout=25).json()
                if result.get("code")!="Ok" or not result.get("routes"): st.error("ไม่พบเส้นทางขับรถระหว่างจุดที่เลือก")
                else:
                    route=result["routes"][0]; st.session_state.route_km=route["distance"]/1000
                    st.session_state.duration_min=round(route["duration"]/60)
                    st.session_state.route_coords=[[lat,lon] for lon,lat in route["geometry"]["coordinates"]]
                    st.rerun()
            except (requests.RequestException,KeyError,ValueError) as e: st.error(f"คำนวณเส้นทางไม่สำเร็จ: {e}")
    with b:
        if st.button("ล้างหมุดและเส้นทาง", use_container_width=True):
            for k in ["origin","destination","route_km","duration_min","route_coords"]: st.session_state[k]=None
            st.rerun()
    if st.session_state.origin: st.success("ต้นทาง: "+st.session_state.origin["label"])
    if st.session_state.destination: st.success("ปลายทาง: "+st.session_state.destination["label"])
    if st.session_state.route_km is not None:
        mins=st.session_state.duration_min
        st.info(f"ระยะทางขาไป {st.session_state.route_km:.2f} กม. • เวลาโดยประมาณ {mins//60} ชม. {mins%60} นาที")

with right:
    st.markdown("### 2. ข้อมูลรถและน้ำมัน")
    vehicle=st.selectbox("เลือกรุ่นรถ",["กำหนดเอง"]+list(VEHICLES.keys()))
    default_eff=VEHICLES.get(vehicle,20)
    efficiency=st.number_input("อัตราสิ้นเปลือง (กม./ลิตร)",min_value=.1,max_value=100.0,value=float(default_eff),step=.5)
    fuel=st.selectbox("ชนิดน้ำมัน",list(FUEL_PRICES.keys()))
    fuel_price=st.number_input("ราคาน้ำมัน (บาท/ลิตร)",min_value=.01,value=float(FUEL_PRICES[fuel]),step=.5)
    distance_default=float(st.session_state.route_km or 0)
    distance=st.number_input("ระยะทางขาไป (กม.)",min_value=0.0,value=distance_default,step=1.0,format="%.2f",help="ระบบจะเติมระยะทางให้อัตโนมัติเมื่อคำนวณเส้นทางสำเร็จ หรือกรอกเองได้")
    trips=st.number_input("จำนวนเที่ยว",min_value=1,value=1,step=1)
    if st.button("คำนวณค่าน้ำมัน",type="primary",use_container_width=True):
        if distance<=0: st.error("กรุณากำหนดระยะทางหรือคำนวณเส้นทางก่อน")
        else:
            litres=(distance*trips)/efficiency; cost=litres*fuel_price
            st.session_state.calculation={"cost":cost,"litres":litres,"km":distance*trips,"vehicle":vehicle,"fuel":fuel,"price":fuel_price,"eff":efficiency,"trips":trips}
    calc=st.session_state.get("calculation")
    if calc:
        st.markdown("---")
        st.markdown("### ผลการคำนวณ")
        st.metric("ค่าใช้จ่ายน้ำมันโดยประมาณ",f"฿{calc['cost']:,.2f}")
        x,y=st.columns(2)
        x.metric("ปริมาณน้ำมัน",f"{calc['litres']:.2f} ลิตร")
        y.metric("ระยะทางรวม",f"{calc['km']:.2f} กม.")
        st.caption(f"{calc['vehicle']} • {calc['fuel']} {calc['price']:.2f} บาท/ลิตร • {calc['eff']} กม./ลิตร • {calc['trips']} เที่ยว")

st.markdown("---")
st.caption("FuelWise • แผนที่ใช้ OpenStreetMap, ค้นหาสถานที่ด้วย Nominatim และคำนวณเส้นทางด้วย OSRM ซึ่งต้องเชื่อมต่ออินเทอร์เน็ต")
