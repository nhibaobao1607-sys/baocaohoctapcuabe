import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Báo cáo học tập", layout="wide")
st.title("📘 BÁO CÁO HỌC TẬP")

# ================== THÔNG TIN CHUNG ==================
with st.expander("ℹ️ Thông tin học sinh", expanded=True):
    student_name = st.text_input("Tên học sinh", "Quốc Anh")
    age = st.text_input("Tuổi", "5 tuổi")
    period = st.text_input("Thời gian", "Tháng / Năm")

# ================== KHỞI TẠO DATA ==================
if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(
        columns=["Ngày", "Nội dung học", "Bé đã làm rất tốt các phần sau: ", "Tuy nhiên, cần cải thiện thêm: ", "Đánh giá"]
    )

if "edit_index" not in st.session_state:
    st.session_state.edit_index = None

# ================== THÊM / SỬA BUỔI HỌC ==================
st.divider()
st.subheader("➕ Thêm / ✏️ Sửa buổi học")

with st.form("lesson_form", clear_on_submit=True):
    lesson_date = st.date_input(
        "📅 Ngày học",
        value=date.today() if st.session_state.edit_index is None
        else pd.to_datetime(
            st.session_state.data.loc[st.session_state.edit_index, "Ngày"],
            dayfirst=True
        )
    )

    content = st.text_area(
        "📚 Nội dung học ",
        value="" if st.session_state.edit_index is None
        else st.session_state.data.loc[st.session_state.edit_index, "Nội dung học"],
        height=120
    )

    col1, col2 = st.columns(2)
    with col1:
        pros = st.text_area(
            "✅ Bé đã làm rất tốt các phần sau: ",
            value="" if st.session_state.edit_index is None
            else st.session_state.data.loc[st.session_state.edit_index, "Bé đã làm rất tốt các phần sau: "],
            height=100
        )
    with col2:
        cons = st.text_area(
            "⚠️ Tuy nhiên, cần cải thiện thêm: ",
            value="" if st.session_state.edit_index is None
            else st.session_state.data.loc[st.session_state.edit_index, "Tuy nhiên, cần cải thiện thêm: "],
            height=100
        )

    rating_options = ["Xuất sắc", "Tốt", "Khá", "Cần cố gắng"]
    progress = st.selectbox(
        "📊 Đánh giá",
        rating_options,
        index=0 if st.session_state.edit_index is None
        else rating_options.index(
            st.session_state.data.loc[st.session_state.edit_index, "Đánh giá"]
        )
    )

    save_btn = st.form_submit_button("💾 LƯU")

    if save_btn:
        new_row = {
            "Ngày": lesson_date.strftime("%d/%m/%Y"),
            "Nội dung học": content,
            "Ưu điểm": pros,
            "Nhược điểm": cons,
            "Đánh giá": progress
        }

        if st.session_state.edit_index is None:
            st.session_state.data = pd.concat(
                [st.session_state.data, pd.DataFrame([new_row])],
                ignore_index=True
            )
        else:
            st.session_state.data.loc[st.session_state.edit_index] = new_row
            st.session_state.edit_index = None

        st.rerun()

# ================== TÌM KIẾM & LỌC ==================
st.divider()
st.subheader("🔍 Tìm kiếm & lọc")

search_text = st.text_input("🔎 Tìm trong nội dung học")
filter_rating = st.multiselect(
    "📊 Lọc theo đánh giá",
    ["Xuất sắc", "Tốt", "Khá", "Cần cố gắng"],
    default=["Xuất sắc", "Tốt", "Khá", "Cần cố gắng"]
)

df = st.session_state.data.copy()

if search_text:
    df = df[df["Nội dung học"].str.contains(search_text, case=False, na=False)]

df = df[df["Đánh giá"].isin(filter_rating)]

# ================== DANH SÁCH BUỔI HỌC (RÚT GỌN) ==================
st.divider()
st.subheader("📋 Danh sách buổi học")

# Khởi tạo số buổi hiển thị
if "visible_count" not in st.session_state:
    st.session_state.visible_count = 5

if df.empty:
    st.info("Không có dữ liệu phù hợp.")
else:
    limit = st.selectbox("Số buổi hiển thị", [5, 10, 20, 50])
    df = df.sort_values("Ngày", ascending=False).head(limit)

    # Sắp xếp theo ngày mới nhất
    df_sorted = df.copy()
    df_sorted["Ngày_sort"] = pd.to_datetime(df_sorted["Ngày"], dayfirst=True)
    df_sorted = df_sorted.sort_values("Ngày_sort", ascending=False)

    # Cắt số buổi cần hiển thị
    visible_df = df_sorted.head(st.session_state.visible_count)

    for idx, row in visible_df.iterrows():
        with st.expander(f"📅 {row['Ngày']} — {row['Đánh giá']}"):
            st.markdown(f"**📚 Nội dung học:**\n\n{row['Nội dung học']}")
            st.markdown(f"**✅ Ưu điểm:**\n\n{row['Ưu điểm']}")
            st.markdown(f"**⚠️ Nhược điểm:**\n\n{row['Nhược điểm']}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ Sửa", key=f"edit_{idx}"):
                    st.session_state.edit_index = idx
                    st.rerun()
            with col2:
                if st.button("❌ Xóa", key=f"delete_{idx}"):
                    st.session_state.data = (
                        st.session_state.data.drop(idx).reset_index(drop=True)
                    )
                    st.rerun()

    # ====== NÚT XEM THÊM ======
    if st.session_state.visible_count < len(df_sorted):
        if st.button("➕ Xem thêm buổi học"):
            st.session_state.visible_count += 5
            st.rerun()

# ================== BIỂU ĐỒ (KHÔNG MATPLOTLIB) ==================
st.divider()
st.subheader("📊 Thống kê & xu hướng")

if not st.session_state.data.empty:
    rating_score = {
        "Cần cố gắng": 1,
        "Khá": 2,
        "Tốt": 3,
        "Xuất sắc": 4
    }

    chart_df = st.session_state.data.copy()
    chart_df["Score"] = chart_df["Đánh giá"].map(rating_score)
    chart_df["Ngày"] = pd.to_datetime(chart_df["Ngày"], dayfirst=True)
    chart_df = chart_df.sort_values("Ngày")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Số buổi theo mức đánh giá")
        bar_data = chart_df["Đánh giá"].value_counts()
        st.bar_chart(bar_data)

    with col2:
        st.markdown("### 📈 Xu hướng tiến bộ theo thời gian")
        st.line_chart(chart_df.set_index("Ngày")["Score"])

    st.markdown("### 🧮 Tỷ lệ % đánh giá")
    percent = chart_df["Đánh giá"].value_counts(normalize=True) * 100
    st.dataframe(percent.round(1).astype(str) + " %")

else:
    st.info("Chưa có dữ liệu để thống kê.")

st.caption("📌 Báo cáo cập nhật sau mỗi buổi học")
