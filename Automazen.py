# car_inspection_streamlit.py
import streamlit as st
from fpdf import FPDF
import datetime
import os

# ---------------------- Configuration ----------------------
SHOP_NAME = "AUTO MAZEN"
SHOP_ADDRESS = "Precision. Performance. Detailing."
SHOP_PHONE = ""
LOGO_PATH = "logo.jpeg"  # Place your logo file here
REPORTS_DIR = "reports"

if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

CHECK_ITEMS = [
    "Engine - Visual & Oil Leaks",
    "Engine - Compression / Idle / Noises",
    "Transmission / Clutch",
    "Brakes - Pads / Rotors / Fluid",
    "Suspension & Steering",
    "Tires - Tread & Pressure",
    "Exhaust System",
    "Cooling System - Radiator / Hoses",
    "Battery & Charging System",
    "Lights & Electrical",
    "Air Conditioning / Heating",
    "Interior - Seats / Electronics",
    "Body - Rust / Paint / Panels",
    "Frame & Underbody",
    "Test Drive - Noise / Vibration / Handling",
]

RECOMMENDATIONS = [
    "Buy as-is",
    "Negotiate price (minor issues)",
    "Get major repairs before buying",
    "Avoid purchase - too risky",
]

# ---------------------- PDF Helper ----------------------
class InspectionPDF(FPDF):
    def header(self):
        # Add logo if exists
        if LOGO_PATH and os.path.exists(LOGO_PATH):
            try:
                self.image(LOGO_PATH, 10, 8, 30)  # x, y, width
            except:
                pass
        self.set_font('Arial', 'B', 14)
        self.cell(0, 6, SHOP_NAME, ln=True, align='R')
        self.set_font('Arial', '', 9)
        self.cell(0, 5, SHOP_ADDRESS + (' | ' + SHOP_PHONE if SHOP_PHONE else ''), ln=True, align='R')
        self.ln(6)

    def footer(self):
        self.set_y(-20)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 5, f'Report generated: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}', ln=True, align='L')
        self.cell(0, 5, 'Thank you for choosing ' + SHOP_NAME, ln=True, align='R')

# ---------------------- Streamlit App ----------------------
st.set_page_config(page_title="Car Inspection Report")
st.title("Pre-Purchase Vehicle Inspection Report")

# Client & Vehicle Details
st.subheader("Client & Vehicle Information")
client_name = st.text_input("Client Name")
client_phone = st.text_input("Phone")
inspector = st.text_input("Inspector")
vehicle_model = st.text_input("Make / Model")
vehicle_year = st.text_input("Year")
vehicle_vin = st.text_input("VIN / Reg")

# Checklist
st.subheader("Inspection Checklist")
check_data = []
for item in CHECK_ITEMS:
    st.markdown(f"**{item}**")
    col1, col2, col3 = st.columns([1, 3, 1])
    status = col1.selectbox("Status", ["Pass", "Minor", "Major"], key=item+"status")
    notes = col2.text_input("Notes", key=item+"notes")
    cost = col3.number_input("Est Cost", min_value=0.0, value=0.0, step=1.0, key=item+"cost")
    check_data.append((item, status, notes, cost))

# Summary and Recommendation
st.subheader("Summary & Recommendation")
summary = st.text_area("Summary / Notes")
recommendation = st.selectbox("Recommendation", RECOMMENDATIONS)
manual_total = st.number_input("Estimated Total Repair Cost", min_value=0.0, value=0.0)

# Generate PDF
if st.button("Generate PDF Report"):
    total_calculated = sum(cost for _, _, _, cost in check_data)
    final_total = manual_total if manual_total > 0 else total_calculated

    pdf = InspectionPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, 'Pre-Purchase Vehicle Inspection Report', ln=True, align='C')
    pdf.ln(4)

    # Client & Vehicle block
    pdf.set_font('Arial', '', 10)
    pdf.cell(40, 6, f'Client: {client_name}', ln=0)
    pdf.cell(0, 6, f'Date: {datetime.datetime.now().strftime("%Y-%m-%d")}', ln=1)
    pdf.cell(40, 6, f'Phone: {client_phone}', ln=0)
    pdf.cell(0, 6, f'Inspector: {inspector}', ln=1)
    pdf.cell(80, 6, f'Vehicle: {vehicle_model} ({vehicle_year})', ln=1)
    pdf.cell(0, 6, f'VIN/Reg: {vehicle_vin}', ln=1)
    pdf.ln(4)

    # Checklist table
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(90, 6, 'Item', border=1)
    pdf.cell(24, 6, 'Status', border=1)
    pdf.cell(58, 6, 'Notes', border=1)
    pdf.cell(18, 6, 'Est Cost', border=1, ln=1)

    pdf.set_font('Arial', '', 9)
    for item, status, notes, cost in check_data:
        pdf.cell(90, 6, item[:60], border=1)
        pdf.cell(24, 6, status, border=1)
        pdf.cell(58, 6, notes[:50], border=1)
        pdf.cell(18, 6, f'{cost:.2f}', border=1, ln=1)

    pdf.ln(4)
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(0, 6, f'Total Estimated Repair Cost: {final_total:.2f}', ln=1)
    pdf.ln(4)

    pdf.cell(0, 6, 'Summary / Notes:', ln=1)
    pdf.set_font('Arial', '', 10)
    pdf.multi_cell(0, 6, summary or 'No additional notes provided.')
    pdf.ln(4)
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(0, 6, 'Recommendation:', ln=1)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, recommendation, ln=1)

    pdf.ln(12)
    pdf.cell(0, 6, 'Inspector Signature: ______________________         Client Signature: ______________________', ln=1)

    # Save PDF temporarily
    safe_client = ''.join(c for c in client_name if c.isalnum() or c in (' ', '-', '_')).strip() or 'client'
    pdf_file = f"{REPORTS_DIR}/PPI_{safe_client}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf.output(pdf_file)

    with open(pdf_file, "rb") as f:
        st.download_button("Download PDF Report", f, file_name=os.path.basename(pdf_file))
