import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet



#  Helper Function: Validate all Data in Excel
#______________________________________________

def validate_fuel_data(df):

# Check if the Excel file contains all required columns.
# Raises ValueError if any are missing.

    required_columns = [
        'Rod_ID',
        'Vendor',
        'Batch_Number',
        'Pellet_Density',
        'Rod_Length',
        'Diameter',
        'Cladding_Thickness',
        'Operating_Temperature',
        'Pressure',
        'Manufacturing_Defect',
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns in Excel file: {missing}')
    return True


#  User Input: Excel File
#_____________________________

input_file = input('Enter path to fuel data Excel file ').strip()
df = pd.read_excel(input_file) #, engine = 'openpyxl') 

# Validate uploaded file
validate_fuel_data(df)

#  Manufacturing Tolerance Check
#___________________________________

# Define tolerances
length_min = 3990.0
length_max = 4010.0

diameter_min = 9.45
diameter_max = 9.60

cladding_min = 0.55
cladding_max = 0.60

# Check tolerances
df['Length_Out_of_Tolerance'] = (df['Rod_Length'] < length_min) | (df['Rod_Length'] > length_max )

df['Diameter_Out_of_Tolerance'] = (df['Diameter'] < diameter_min) | (df['Diameter'] > diameter_max )

df['Cladding_Out_of_Tolerance'] = (df['Cladding_Thickness'] < cladding_min) | (df['Cladding_Thickness'] > cladding_max )

# Overall failure flag
df['Manufacturing_Issue'] = (
    df['Length_Out_of_Tolerance'] |
    df['Diameter_Out_of_Tolerance'] |
    df['Cladding_Out_of_Tolerance']

)

#   Vendor Reliability Analysis
#_________________________________

vendor_stats = df.groupby('Vendor').agg(
    Total_Rods = ('Rod_ID','count'),
    Defective_Rods = ('Manufacturing_Issue','sum')
)

vendor_stats['Defect_Rate_%'] = (
    vendor_stats['Defective_Rods'] /
    vendor_stats['Total_Rods']
) * 100

vendor_stats['Reliability_Score'] = 100 - vendor_stats['Defect_Rate_%']

vendor_stats = vendor_stats.round(2)
vendor_stats = vendor_stats.reset_index()

#   Batch Quality Analysis
#_______________________________

batch_stats = df.groupby('Batch_Number').agg(
    Total_Rods = ('Rod_ID','count'),
    Defective_Rods = ('Manufacturing_Issue','sum')
)

batch_stats['Defect_Rate_%'] = (
    batch_stats['Defective_Rods'] /
    batch_stats['Total_Rods']
) * 100

batch_stats = batch_stats.round(2)
batch_stats = batch_stats.reset_index()

#  Manufacturing Issue Distribution Plot
#_________________________________________

plt.figure()

df["Manufacturing_Issue"] = df["Manufacturing_Issue"].astype(int)
df['Manufacturing_Issue'].value_counts().plot(kind='bar')
plt.title('Manufacturing Issue Distribution')
plt.xlabel('Issue Status (0 = Good, 1 = Issue)')
plt.ylabel('Number of Fuel Rods')
plt.ylim(0,1000)
plt.xticks(rotation=0)

plt.tight_layout()
plt.savefig('manufacturing_issue_distribution.png')

plt.close()

#  Vendor Defect Rate Plot
#__________________________

plt.figure()

plt.bar(
    vendor_stats["Vendor"], 
    vendor_stats["Defect_Rate_%"]
)

plt.title('Fuel Vendor Defect Rate')
plt.xlabel('Vendor')
plt.ylabel('Defect Rate (%)')
plt.xticks(rotation=0)

plt.tight_layout()
plt.savefig('vendor_defect_rates.png')

plt.close()

#   Batch Defect Rate Plot
#____________________________

plt.figure()

plt.bar(
    batch_stats["Batch_Number"], 
    batch_stats["Defect_Rate_%"]
)

plt.title('Fuel Batch Defect Rate')
plt.xlabel('Batch Number')
plt.ylabel('Defect Rate (%)')
plt.xticks(rotation=0)

plt.tight_layout()
plt.savefig('batch_defect_rates.png')

plt.close()

#  Monte Carlo Simulation
#__________________________

n_rods = len(df)

# Variation in rod measurements
length_mc = np.random.normal(df['Rod_Length'], 5)
diameter_mc = np.random.normal(df['Diameter'], 0.02)
cladding_mc = np.random.normal(df['Cladding_Thickness'], 0.01)

# Apply defect criteria 
length_fail = (length_mc < length_min) | (length_mc > length_max )
diameter_fail = (diameter_mc < diameter_min) | (diameter_mc> diameter_max )
cladding_fail = (cladding_mc < cladding_min) | (cladding_mc > cladding_max )

mc_defects = ((length_fail.astype(int) + diameter_fail.astype(int) + cladding_fail.astype(int)) >= 2).astype(int)
actual_defects = df["Manufacturing_Issue"].sum() 

# Monte Carlo stats
mc_defective_rods = mc_defects.sum()
mc_defect_rate = round(mc_defective_rods / n_rods * 100, 2)

# Given data stats
actual_defective_rods = actual_defects.sum()
actual_defect_rate = round(actual_defective_rods / n_rods * 100, 2)

# Monte Carlo histogram

plt.figure()
plt.hist(length_mc - df["Rod_Length"], bins=40)  # showing variation for visualization
plt.title('Monte Carlo Rod Length Variation')
plt.xlabel("Length Deviation (mm)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig('monte_carlo_length_variation.png')
plt.close()

#  Report Summary
#__________________
best_vendor = vendor_stats.loc[vendor_stats["Defect_Rate_%"].idxmin(), "Vendor"]
worst_vendor = vendor_stats.loc[vendor_stats["Defect_Rate_%"].idxmax(), "Vendor"]

summary_text = f"""
Engineering Summary

Total rods analyzed: {len(df)}

Best performing vendor: {best_vendor}

Highest defect rate vendor: {worst_vendor}

Overall fleet defect rate: {actual_defect_rate:.2f}%

Monte Carlo predicted defect rate: {mc_defect_rate:.2f}%

Difference Between Simulation and Observed Data: {abs(actual_defect_rate - mc_defect_rate):.2f}%
"""

#  Excel Export File of Nuclear Analysis
#__________________________________________

with pd.ExcelWriter("nuclear_fuel_rod_analysis_summary.xlsx") as writer:
    df.to_excel(writer, sheet_name="Rod_Data", index=False)
    vendor_stats.to_excel(writer, sheet_name="Vendor_Reliability")
    batch_stats.to_excel(writer, sheet_name="Batch_Quality")

print('Excel engineering summary created')

#   PDF Engineering Report
#____________________________

styles = getSampleStyleSheet()

elements = []

elements.append(Paragraph('Nuclear Fuel Rod Reliability Report', styles['Title']))
elements.append(Spacer(1,20))

# Overall Summary
total_rods = len(df)
defective_rods = df["Manufacturing_Issue"].sum()
defect_rate = round((defective_rods / total_rods)*100,2)

elements.append(Paragraph('Overall Inspection Results', styles['Heading2']))
elements.append(Paragraph(f'Total Fuel Rods Analyzed: {total_rods}', styles['BodyText']))
elements.append(Paragraph(f'Defective Fuel Rods: {defective_rods}', styles['BodyText']))
elements.append(Paragraph(f'Defect Rate: {defect_rate}%', styles['BodyText']))
elements.append(Spacer(1,20))

# Vendor Reliability Analysis
elements.append(Paragraph('Vendor Reliability Analysis', styles ['Heading2']))
elements.append(Spacer(1,10))

vendor_table_data = [vendor_stats.columns.tolist()] + vendor_stats.values.tolist()
vendor_table = Table(vendor_table_data)

vendor_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),colors.grey),
    ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),
    ('GRID',(0,0),(-1,-1),1,colors.black),
    ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')    
]))

elements.append(vendor_table)
elements.append(Spacer(1,20))

# Batch Quality Analysis

elements.append(Paragraph('Batch Quality Analysis', styles ['Heading2']))
elements.append(Spacer(1,10))

batch_table_data = [batch_stats.columns.tolist()] + batch_stats.values.tolist()
batch_table = Table(batch_table_data)

batch_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),colors.grey),
    ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),
    ('GRID',(0,0),(-1,-1),1,colors.black),
    ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')    
]))

elements.append(batch_table)
elements.append(Spacer(1,20))

# Monte Carlo Validation Table 
elements.append(Paragraph('Monte Carlo Simulation Validation', styles['Heading2']))
elements.append(Spacer(1,10))
validation_data = [
    ['Metric', 'Actual', 'Monte Carlo Predicted'],
    ['Defective Rods', actual_defective_rods, mc_defective_rods],
    ['Defect Rate (%)', actual_defect_rate, mc_defect_rate]
]
validation_table = Table(validation_data)
validation_table.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(-1,0),colors.grey),
    ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),
    ('GRID',(0,0),(-1,-1),1,colors.black),
    ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')
]))
elements.append(validation_table)
elements.append(Spacer(1,120))

# Plots

elements.append(Paragraph('Nuclear Fuel Analysis Plots', styles['Heading2']))
elements.append(Image('vendor_defect_rates.png', width = 400, height = 250))
elements.append(Spacer(1,10))
elements.append(Image('batch_defect_rates.png', width = 400, height = 250))
elements.append(Spacer(1,10))
elements.append(Image('manufacturing_issue_distribution.png', width = 400, height = 250))
elements.append(Spacer(1,10))
elements.append(Image('monte_carlo_length_variation.png', width = 400, height = 250))
elements.append(Spacer(1,20))

# Summary
styles = getSampleStyleSheet()

elements.append(Paragraph("Engineering Summary", styles['Heading2']))
elements.append(Spacer(1,10))

for line in summary_text.strip().split("\n"):
    elements.append(Paragraph(line, styles['Normal']))
    elements.append(Spacer(1,5))


#  Generate PDF

report = SimpleDocTemplate('fuel_reliability_engineering_report.pdf')
report.build(elements)

print("\nAll analysis complete!")
print("Excel dashboard and PDF report generated successfully.")
