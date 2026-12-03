import streamlit as st
import pandas as pd
from playwright.sync_api import sync_playwright
import time

st.set_page_config(page_title="Bulk Warranty Checker", layout="wide")
st.title("💻 Multi-Brand Bulk Warranty Checker")

brand = st.selectbox("Laptop Brand Select Karein:", ["Apple (MacBook)", "Lenovo", "Dell", "HP"])
input_method = st.radio("Serial Numbers kaise dena chahte hain?", ["Paste List (Line by Line)", "Upload CSV/Excel"])

serial_numbers = []

if input_method == "Paste List (Line by Line)":
    raw_text = st.text_area("Yahan serial numbers paste karein (ek line mein ek):", height=150, placeholder="C02XXXXX\nPF3XXXXX")
    if raw_text:
        serial_numbers = [line.strip() for line in raw_text.split("\n") if line.strip()]
else:
    uploaded_file = st.file_uploader("CSV ya Excel file upload karein (Column ka naam 'Serial' hona chahiye)", type=["csv", "xlsx"])
    if uploaded_file:
        df_in = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
        if 'Serial' in df_in.columns:
            serial_numbers = df_in['Serial'].dropna().astype(str).str.strip().tolist()
        else:
            st.error("File mein 'Serial' naam ka column nahi mila!")

def check_apple(page, sn):
    try:
        # Fast load (sirf DOM ready hone ka wait, poori images/scripts ka nahi)
        page.goto("https://checkcoverage.apple.com/?locale=en_IN", wait_until="domcontentloaded", timeout=25000)
        
        serial_box = page.get_by_label("Enter a serial number").or_(page.locator("input[type='text']").first)
        serial_box.wait_for(state="visible", timeout=10000)
        serial_box.fill(sn)
        
        captcha_box = page.get_by_label("CAPTCHA").or_(page.locator("input[type='text']").nth(1))
        if captcha_box.count() > 0:
            captcha_box.focus()

        # Har 100ms (0.1 sec) mein check karega jaise hi result ya error aaye
        for _ in range(600): # Max 60 seconds wait for CAPTCHA input
            time.sleep(0.1)
            body_text = page.locator("body").inner_text()
            
            # 1. Instant check: Incorrect Serial Number
            if ("Please enter a valid serial number" in body_text or 
                "isn’t valid" in body_text or 
                "isn't valid" in body_text or
                "unable to complete your request" in body_text.lower()):
                return "N/A", "Incorrect Serial Number"
            
            # 2. Instant check: Result page open ho gaya (CAPTCHA box gayab + details visible)
            if captcha_box.count() == 0 or not captcha_box.is_visible():
                # Ensure result headings/text rendered
                if any(k in body_text for k in ["Repairs and Service", "Purchase Date", "Expired", "Active", "Coverage"]):
                    status = "In Warranty" if ("Active" in body_text or "Estimated Expiration Date" in body_text) else "Expired"
                    headings = page.locator("h1, h2, h3").all_inner_texts()
                    model = next((h.strip() for h in headings if any(k in h for k in ["MacBook", "iMac", "Mac", "iPad", "iPhone", "AirPods", "Watch"])), "Apple Device")
                    return model, status

        return "Not Found", "Not Found (Timeout)"
    except Exception:
        return "Error", "Not Found"

def check_lenovo(page, sn):
    try:
        page.goto("https://pcsupport.lenovo.com/in/en/warranty-lookup#/", wait_until="domcontentloaded", timeout=25000)
        page.wait_for_selector("input[placeholder*='Serial']", timeout=10000)
        page.fill("input[placeholder*='Serial']", sn)
        page.keyboard.press("Enter")
        
        for _ in range(100): # Max 10 seconds polling every 100ms
            time.sleep(0.1)
            body_text = page.locator("body").inner_text()
            if "No products were found" in body_text or "invalid" in body_text.lower():
                return "N/A", "Incorrect Serial Number"
            if "In Warranty" in body_text or "Expired" in body_text:
                model = page.locator(".prod-name").inner_text().strip() if page.locator(".prod-name").count() > 0 else "Lenovo Laptop"
                status = "In Warranty" if "In Warranty" in body_text else "Expired"
                return model, status
                
        return "Not Found", "Not Found"
    except Exception:
        return "Error", "Not Found"

if st.button("🚀 Start Warranty Check") and serial_numbers:
    st.info(f"Total {len(serial_numbers)} serial numbers check ho rahe hain. Browser window ko band na karein.")
    results = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        for idx, sn in enumerate(serial_numbers):
            status_text.text(f"Checking ({idx+1}/{len(serial_numbers)}): {sn}")
            
            if len(sn) < 7 or not sn.isalnum():
                results.append({"Serial Number": sn, "Model Number": "N/A", "Warranty Status": "Incorrect Serial Number"})
            else:
                if brand == "Apple (MacBook)":
                    model, status = check_apple(page, sn)
                elif brand == "Lenovo":
                    model, status = check_lenovo(page, sn)
                else:
                    model, status = "Pending Setup", "Not Found"
                
                results.append({
                    "Serial Number": sn,
                    "Model Number": model,
                    "Warranty Status": status
                })
            
            progress_bar.progress((idx + 1) / len(serial_numbers))
            
        browser.close()
    
    status_text.empty()
    df_out = pd.DataFrame(results)
    st.success("✅ Checking Complete!")
    st.dataframe(df_out, use_container_width=True)
    
    csv = df_out.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Results as CSV",
        data=csv,
        file_name=f"{brand}_warranty_report.csv",
        mime="text/csv",
    )
