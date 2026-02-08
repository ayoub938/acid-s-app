import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os

# إعدادات الملفات
INV_FILE = 'inventory.xlsx'
SALES_FILE = 'sales_log.xlsx'

def init_files():
    if not os.path.exists(INV_FILE):
        pd.DataFrame(columns=['رقم_السلعة', 'اسم_السلعة', 'الكمية']).to_excel(INV_FILE, index=False)
    if not os.path.exists(SALES_FILE):
        pd.DataFrame(columns=['تاريخ_البيع', 'رقم_السلعة', 'اسم_السلعة', 'الكمية_المباعة', 'سعر_البيع_للوحدة', 'الإجمالي']).to_excel(SALES_FILE, index=False)

init_files()

# واجهة الموقع
st.set_page_config(page_title="أسيد للأقمصة", page_icon="")
st.title(" محل أسيد للأقمصة")

menu = ["🛒 تسجيل بيع", "➕ إضافة مخزون", "🔍 عرض المخزون", "📈 تقرير الأسبوع"]
choice = st.sidebar.selectbox("القائمة الرئيسية", menu)

if choice == "🔍 عرض المخزون":
    st.subheader("📦 حالة البضاعة حالياً")
    df = pd.read_excel(INV_FILE)
    st.dataframe(df, use_container_width=True)

elif choice == "🛒 تسجيل بيع":
    st.subheader("💰 تسجيل بيع جديد")
    df_inv = pd.read_excel(INV_FILE)
    with st.form("sale"):
        p_id = st.selectbox("اختر كود القميص", df_inv['رقم_السلعة'].tolist())
        qty = st.number_input("الكمية", min_value=1)
        price = st.number_input("سعر البيع", min_value=0)
        if st.form_submit_button("تأكيد العملية"):
            # منطق التحديث
            idx = df_inv.index[df_inv['رقم_السلعة'] == p_id].tolist()[0]
            if df_inv.at[idx, 'الكمية'] >= qty:
                df_inv.at[idx, 'الكمية'] -= qty
                df_inv.to_excel(INV_FILE, index=False)
                # سجل المبيعات
                new_sale = {'تاريخ_البيع': datetime.now(), 'رقم_السلعة': p_id,
                            'اسم_السلعة': df_inv.at[idx, 'اسم_السلعة'], 'الكمية_المباعة': qty,
                            'سعر_البيع_للوحدة': price, 'الإجمالي': qty * price}
                df_sales = pd.read_excel(SALES_FILE)
                df_sales = pd.concat([df_sales, pd.DataFrame([new_sale])], ignore_index=True)
                df_sales.to_excel(SALES_FILE, index=False)
                st.success("تم التسجيل!")
            else: st.error("المخزون لا يكفي")

elif choice == "📈 تقرير الأسبوع":
    st.subheader("📊 أرباح آخر 7 أيام")
    df_s = pd.read_excel(SALES_FILE)
    df_s['تاريخ_البيع'] = pd.to_datetime(df_s['تاريخ_البيع'], format='mixed')
    week_data = df_s[df_s['تاريخ_البيع'] >= (datetime.now() - timedelta(days=7))]
    st.table(week_data)
    st.metric("مجموع المبيعات", f"{week_data['الإجمالي'].sum():,} دج")

elif choice == "➕ إضافة مخزون":
    st.subheader("📥 إضافة سلعة جديدة")
    with st.form("add"):
        c1, c2, c3 = st.columns(3)
        nid = c1.text_input("الكود")
        nname = c2.text_input("الاسم")
        nqty = c3.number_input("الكمية", min_value=1)
        if st.form_submit_button("إضافة"):
            df = pd.read_excel(INV_FILE)
            new_item = {'رقم_السلعة': nid, 'اسم_السلعة': nname, 'الكمية': nqty}
            df = pd.concat([df, pd.DataFrame([new_item])], ignore_index=True)
            df.to_excel(INV_FILE, index=False)
            st.success("تمت الإضافة")
