import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta

# إعدادات ملفات الإكسل (نفس الملفات لضمان بقاء بياناتك السابقة)
INV_FILE = 'inventory.xlsx'
SALES_FILE = 'sales_log.xlsx'


def init_files():
    if not os.path.exists(INV_FILE):
        pd.DataFrame(columns=['رقم_السلعة', 'اسم_السلعة', 'الكمية']).to_excel(INV_FILE, index=False)
    if not os.path.exists(SALES_FILE):
        pd.DataFrame(columns=['تاريخ_البيع', 'رقم_السلعة', 'اسم_السلعة', 'الكمية_المباعة', 'سعر_البيع_للوحدة',
                              'الإجمالي']).to_excel(SALES_FILE, index=False)


init_files()

# إعداد واجهة الموقع
st.set_page_config(page_title="أسيد للأقمصة ", page_icon="", layout="wide")

st.title("أسيد للأقمصة")
st.markdown("---")

# القائمة الجانبية للتنقل
menu = ["🛒 تسجيل عملية بيع", "➕ إضافة مخزون", "🔍 عرض وبحث المخزون", "📈 تقرير المبيعات الأسبوعي"]
choice = st.sidebar.selectbox("القائمة الرئيسية", menu)

# --- 1. عرض وبحث المخزون ---
if choice == "🔍 عرض وبحث المخزون":
    st.header("📦 حالة المخزون الحالي")
    df_inv = pd.read_excel(INV_FILE)
    search_query = st.text_input("بحث عن قميص (بالاسم أو الكود)")

    if search_query:
        df_inv = df_inv[df_inv['اسم_السلعة'].str.contains(search_query, na=False) |
                        df_inv['رقم_السلعة'].astype(str).str.contains(search_query)]

    st.dataframe(df_inv, use_container_width=True)

# --- 2. تسجيل عملية بيع ---
elif choice == "🛒 تسجيل عملية بيع":
    st.header("💰 تسجيل بيع جديد")
    df_inv = pd.read_excel(INV_FILE)

    with st.form("sale_form"):
        p_id = st.selectbox("اختر كود السلعة", df_inv['رقم_السلعة'].unique())
        qty = st.number_input("الكمية المباعة", min_value=1, step=1)
        price = st.number_input("سعر البيع للوحدة (دج)", min_value=0.0)
        submitted = st.form_submit_button("تأكيد العملية")

        if submitted:
            idx = df_inv.index[df_inv['رقم_السلعة'] == p_id].tolist()[0]
            if df_inv.at[idx, 'الكمية'] >= qty:
                # تحديث المخزون
                df_inv.at[idx, 'الكمية'] -= qty
                df_inv.to_excel(INV_FILE, index=False)

                # تسجيل المبيعات مع تنسيق التاريخ الصحيح
                new_sale = {
                    'تاريخ_البيع': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'رقم_السلعة': p_id,
                    'اسم_السلعة': df_inv.at[idx, 'اسم_السلعة'],
                    'الكمية_المباعة': qty,
                    'سعر_البيع_للوحدة': price,
                    'الإجمالي': qty * price
                }
                df_sales = pd.read_excel(SALES_FILE)
                df_sales = pd.concat([df_sales, pd.DataFrame([new_sale])], ignore_index=True)
                df_sales.to_excel(SALES_FILE, index=False)

                st.success(f"✅ تم بيع {qty} قطع من {df_inv.at[idx, 'اسم_السلعة']}!")
                st.balloons()
            else:
                st.error("❌ المخزون غير كافٍ!")

# --- 3. تقرير المبيعات الأسبوعي ---
elif choice == "📈 تقرير المبيعات الأسبوعي":
    st.header("📊 تقرير مبيعات آخر 7 أيام")
    try:
        df_sales = pd.read_excel(SALES_FILE)
        # حل مشكلة التاريخ المذكورة في الصورة
        df_sales['تاريخ_البيع'] = pd.to_datetime(df_sales['تاريخ_البيع'], format='mixed')

        last_week = datetime.now() - timedelta(days=7)
        weekly_data = df_sales[df_sales['تاريخ_البيع'] >= last_week]

        if not weekly_data.empty:
            st.dataframe(weekly_data, use_container_width=True)
            total_sales = weekly_data['الإجمالي'].sum()
            st.metric("إجمالي المبيعات (دج)", f"{total_sales:,.2f}")
        else:
            st.info("لا توجد مبيعات مسجلة في آخر 7 أيام.")
    except Exception as e:
        st.error(f"حدث خطأ في قراءة التقرير: {e}")

# --- 4. إضافة بضاعة جديدة ---
elif choice == "➕ إضافة مخزون":
    st.header("📥 إضافة قمصان جديدة للمخزون")
    with st.form("add_stock"):
        c1, c2, c3 = st.columns(3)
        n_id = c1.text_input("كود السلعة")
        n_name = c2.text_input("اسم القميص")
        n_qty = c3.number_input("الكمية", min_value=1)

        if st.form_submit_button("إضافة للمخزون"):
            df_inv = pd.read_excel(INV_FILE)
            if str(n_id) in df_inv['رقم_السلعة'].astype(str).values:
                idx = df_inv.index[df_inv['رقم_السلعة'].astype(str) == str(n_id)].tolist()[0]
                df_inv.at[idx, 'الكمية'] += n_qty
            else:
                new_item = {'رقم_السلعة': n_id, 'اسم_السلعة': n_name, 'الكمية': n_qty}
                df_inv = pd.concat([df_inv, pd.DataFrame([new_item])], ignore_index=True)

            df_inv.to_excel(INV_FILE, index=False)
            st.success("تم تحديث المخزون بنجاح!")