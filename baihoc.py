import os
import json
import base64
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets", "bai_hoc")

st.set_page_config(
    page_title="Hành Trình Đến Với Văn Học - Bài Học",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.block-container {
    padding-top: 0.5rem;
    padding-bottom: 1rem;
    max-width: 1050px;
}
.stApp {
    background-color: #FFEFEF;
}
div.stButton > button {
    background-color: #FFB6C1;
    color: #FFFFFF;
    font-weight: bold;
    border-radius: 20px;
    border: none;
    padding: 0.4rem 1.2rem;
    transition: 0.2s;
}
div.stButton > button:hover {
    background-color: #FFA07A;
}
.hotspot-area {
    fill: transparent;
    cursor: pointer;
}
</style>
""", unsafe_allow_html=True)

def doc_json(ten_file):
    duong_dan = os.path.join(BASE_DIR, ten_file)
    if not os.path.isfile(duong_dan):
        return {}
    try:
        with open(duong_dan, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def ten_file_tu_duong_dan(path):
    if not path:
        return ""
    return str(path).replace("\\", "/").split("/")[-1]

def lay_kich_thuoc_anh(page_data):
    if isinstance(page_data, dict):
        size = page_data.get("source_size")
        if isinstance(size, (list, tuple)) and len(size) == 2:
            return int(size[0]), int(size[1])
    return 1920, 1080

def chuan_hoa_buttons(page_data):
    if not isinstance(page_data, dict):
        return list()
    buttons = page_data.get("buttons")
    if isinstance(buttons, dict):
        danh_sach = list(buttons.values())
    elif isinstance(buttons, list):
        danh_sach = buttons
    else:
        return list()

    ket_qua = list()
    for btn in danh_sach:
        if not isinstance(btn, dict):
            continue
        coords = btn.get("coords")
        if not isinstance(coords, (list, tuple)) or len(coords) != 4:
            continue
        try:
            x1, x2, y1, y2 = [float(v) for v in coords]
        except Exception:
            continue
        name = str(btn.get("name", "")).strip()
        target = btn.get("target_file") or btn.get("path") or ""
        fname = ten_file_tu_duong_dan(target)
        if not fname and name:
            fname = name if name.lower().endswith(".png") else name + ".png"
        ket_qua.append({
            "x": min(x1, x2),
            "y": min(y1, y2),
            "w": abs(x2 - x1),
            "h": abs(y2 - y1),
            "file": fname
        })
    return ket_qua

def get_img_base64(file_name):
    path = os.path.join(ASSETS_DIR, file_name)
    if not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

du_lieu_menu = doc_json("du_lieu_debug_all.json")
du_lieu_trang_chu = doc_json("du_lieu_debug_nut_giao_dien_chinh.json")
du_lieu_bhcs = doc_json("du_lieu_debug_nut_bai_hoc_cuoc_song.json")
if isinstance(du_lieu_bhcs, dict) and "buttons" in du_lieu_bhcs:
    du_lieu_menu["bai_hoc_cuoc_song"] = du_lieu_bhcs

params = st.query_params

if "lesson" in params:
    lesson_file = ten_file_tu_duong_dan(params["lesson"])
    topic_slug = params.get("from_topic", "")
    if st.button("🌸 Quay Lại Chọn Bài"):
        st.query_params.clear()
        if topic_slug:
            st.query_params["topic"] = topic_slug
        st.rerun()
    b64_lesson = get_img_base64(lesson_file)
    if b64_lesson:
        st.markdown(f'<img src="data:image/png;base64,{b64_lesson}" style="width:100%; border-radius:15px;">', unsafe_allow_html=True)
    else:
        st.error(f"Không tìm thấy ảnh bài học: {lesson_file}")

elif "topic" in params:
    slug = params["topic"]
    if st.button("🌸 Quay Lại Sơ Đồ Lớn"):
        st.query_params.clear()
        st.rerun()
    menu_data = du_lieu_menu.get(slug, {})
    img_name = ten_file_tu_duong_dan(menu_data.get("source_image", "")) or f"menu_{slug}.png"
    b64 = get_img_base64(img_name)
    if b64:
        sw, sh = lay_kich_thuoc_anh(menu_data)
        buttons = chuan_hoa_buttons(menu_data)
        rects_html = ""
        for btn in buttons:
            if btn["file"]:
                rects_html += f'<a href="?lesson={btn["file"]}&from_topic={slug}" target="_self"><rect class="hotspot-area" x="{btn["x"]}" y="{btn["y"]}" width="{btn["w"]}" height="{btn["h"]}" rx="15" /></a>'
        st.markdown(f"""
        <div style="width: 100%; border-radius: 15px; overflow: hidden;">
            <svg viewBox="0 0 {sw} {sh}" style="width: 100%; height: auto; display: block;">
                <image href="data:image/png;base64,{b64}" width="{sw}" height="{sh}" />
                {rects_html}
            </svg>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.error(f"Không tìm thấy ảnh menu: {img_name}")

else:
    img_chinh = ten_file_tu_duong_dan(du_lieu_trang_chu.get("source_image", "")) or "Giao dien chinh.png"
    b64 = get_img_base64(img_chinh)
    if b64:
        sw, sh = lay_kich_thuoc_anh(du_lieu_trang_chu)
        buttons = chuan_hoa_buttons(du_lieu_trang_chu)
        rects_html = ""
        for btn in buttons:
            target = btn["file"]
            if not target:
                continue
            slug = target[5:] if target.startswith("menu_") else target
            slug = slug[:-4] if slug.lower().endswith(".png") else slug
            rects_html += f'<a href="?topic={slug}" target="_self"><rect class="hotspot-area" x="{btn["x"]}" y="{btn["y"]}" width="{btn["w"]}" height="{btn["h"]}" rx="15" /></a>'
        st.markdown(f"""
        <div style="width: 100%; border-radius: 15px; overflow: hidden;">
            <svg viewBox="0 0 {sw} {sh}" style="width: 100%; height: auto; display: block;">
                <image href="data:image/png;base64,{b64}" width="{sw}" height="{sh}" />
                {rects_html}
            </svg>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.error(f"Không tìm thấy ảnh: {img_chinh}")
