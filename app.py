import streamlit as st
import requests
import pandas as pd
import os

# ── Configuration ────────────────────────────────────────────────────────
# Reads BACKEND_URL from Streamlit Cloud secrets (set in Advanced settings)
# or falls back to an environment variable for local testing.
try:
    BACKEND_URL = st.secrets['BACKEND_URL']
except Exception:
    BACKEND_URL = os.environ.get('BACKEND_URL', 'https://superkart-backend.onrender.com')

PREDICT_ENDPOINT = f'{BACKEND_URL}/predict'

st.set_page_config(page_title='SuperKart Sales Forecaster', page_icon='🛒', layout='wide')
st.title('🛒 SuperKart – Sales Revenue Forecaster')
st.markdown('Predict the total sales revenue for a product–store combination.')

# ── Sidebar: Single Prediction ────────────────────────────────────────────
st.sidebar.header('Single Prediction')

product_weight         = st.sidebar.number_input('Product Weight (kg)', min_value=1.0, max_value=30.0, value=12.5, step=0.1)
product_sugar          = st.sidebar.selectbox('Product Sugar Content', ['Low Sugar', 'Regular', 'No Sugar'])
product_allocated_area = st.sidebar.number_input('Product Allocated Area', min_value=0.001, max_value=0.15, value=0.06, step=0.001, format='%.3f')
product_type           = st.sidebar.selectbox('Product Type', [
    'Fruits and Vegetables', 'Snack Foods', 'Frozen Foods', 'Dairy', 'Household',
    'Baking Goods', 'Canned', 'Health and Hygiene', 'Meat', 'Soft Drinks',
    'Breads', 'Hard Drinks', 'Others', 'Starchy Foods', 'Breakfast', 'Seafood'])
product_mrp            = st.sidebar.number_input('Product MRP (₹)', min_value=10.0, max_value=500.0, value=150.0, step=1.0)
store_size             = st.sidebar.selectbox('Store Size', ['High', 'Medium', 'Small'])
store_city_type        = st.sidebar.selectbox('Store City Type', ['Tier 1', 'Tier 2', 'Tier 3'])
store_type             = st.sidebar.selectbox('Store Type', [
    'Departmental Store', 'Supermarket Type1', 'Supermarket Type2', 'Food Mart'])
store_age              = st.sidebar.number_input('Store Age (years)', min_value=0, max_value=50, value=10, step=1)

if st.sidebar.button('Predict Single'):
    payload = {'data': [{
        'Product_Weight'           : product_weight,
        'Product_Sugar_Content'    : product_sugar,
        'Product_Allocated_Area'   : product_allocated_area,
        'Product_Type'             : product_type,
        'Product_MRP'              : product_mrp,
        'Store_Size'               : store_size,
        'Store_Location_City_Type' : store_city_type,
        'Store_Type'               : store_type,
        'Store_Age'                : store_age,
    }]}
    try:
        resp = requests.post(PREDICT_ENDPOINT, json=payload, timeout=60)
        resp.raise_for_status()
        pred_val = resp.json()['predictions'][0]
        st.success(f'Predicted Sales Revenue: **₹{pred_val:,.2f}**')
    except Exception as e:
        st.error(f'Prediction failed: {e}')

# ── Main Area: Batch Prediction ───────────────────────────────────────────
st.subheader('Batch Prediction via CSV Upload')
st.markdown('Upload a CSV file with the required feature columns to get predictions for multiple records.')

uploaded_file = st.file_uploader('Upload CSV', type=['csv'])

if uploaded_file is not None:
    df_upload = pd.read_csv(uploaded_file)
    st.write('Uploaded data preview:', df_upload.head())

    if st.button('Run Batch Prediction'):
        payload = {'data': df_upload.to_dict(orient='records')}
        try:
            resp = requests.post(PREDICT_ENDPOINT, json=payload, timeout=120)
            resp.raise_for_status()
            preds = resp.json()['predictions']
            df_upload['Predicted_Sales'] = preds
            st.success('Batch predictions complete!')
            st.dataframe(df_upload)
            csv_out = df_upload.to_csv(index=False).encode('utf-8')
            st.download_button('Download Predictions CSV', csv_out,
                               file_name='superkart_predictions.csv', mime='text/csv')
        except Exception as e:
            st.error(f'Batch prediction failed: {e}')
