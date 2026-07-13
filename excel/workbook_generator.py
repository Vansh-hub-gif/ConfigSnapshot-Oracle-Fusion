from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from datetime import datetime
import os


DEFAULT_OUTPUT_PATH = "output/Configuration_Workbook.xlsx"


def generate_workbook(data, output_path=None):
    

    workbook = Workbook()

  
    header_font = Font(bold=True, color="FFFFFF")

    header_fill = PatternFill(
        fill_type="solid",
        start_color="1F4E78",
        end_color="1F4E78"
    )
    
    green_fill = PatternFill(
       fill_type="solid",
       start_color="C6EFCE",
       end_color="C6EFCE"
    )

    red_fill = PatternFill(
    fill_type="solid",
    start_color="FFC7CE",
    end_color="FFC7CE"
    ) 

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    center = Alignment(
        horizontal="center",
        vertical="center"
    )

  
    overview_sheet = workbook.active
    overview_sheet.title = "Overview"

    subinventory_sheet = workbook.create_sheet("Subinventories")
    locator_sheet = workbook.create_sheet("Locators")

    overview_sheet["A1"] = "ConfigSnapshot Report"
    overview_sheet["A2"] = "Oracle Fusion Cloud Prototype"

    overview_sheet["A4"] = "Generated Date"
    overview_sheet["B4"] = datetime.now().strftime("%d-%m-%Y")

    overview_sheet["A5"] = "Generated Time"
    overview_sheet["B5"] = datetime.now().strftime("%I:%M %p")

    overview_sheet["A7"] = "Total Organizations"
    overview_sheet["B7"] = len(set(x["organizationCode"] for x in data["subinventories"]))

    overview_sheet["A8"] = "Total Subinventories"
    overview_sheet["B8"] = len(data["subinventories"])

    overview_sheet["A9"] = "Total Locators"
    overview_sheet["B9"] = len(data["locators"])

    overview_sheet["A11"] = "Status"
    overview_sheet["B11"] = "SUCCESS"

    overview_sheet["A1"].font = Font(size=18, bold=True, color="1F4E78")

    overview_sheet["A2"].font = Font(italic=True)

    for cell in ["A4", "A5", "A7", "A8", "A9", "A11"]:
        overview_sheet[cell].font = Font(bold=True)

    overview_sheet["B11"].fill = green_fill
    overview_sheet["B11"].font = Font(bold=True)
    overview_sheet["B11"].alignment = center
    overview_sheet["B11"].border = thin_border
    overview_sheet.column_dimensions["A"].width = 25
    overview_sheet.column_dimensions["B"].width = 25
    overview_sheet.freeze_panes = "A4"
  

    sub_headers = [
        "Organization Code",
        "Organization Name",
        "Subinventory Code",
        "Description",
        "Locator Control Type",
        "Asset Type",
        "Reservable",
        "Nettable",
        "Include In ATP",
        "Default Material Status",
        "Trackable As LPN",
        "Disable Date"
    ]

    for col, header in enumerate(sub_headers, start=1):

        cell = subinventory_sheet.cell(row=1, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center

   

    locator_headers = [
        "Organization Code",
        "Subinventory Code",
        "Locator Value",
        "Aisle",
        "Row",
        "Bin",
        "Description",
        "Locator Type",
        "Material Status",
        "Picking Sequence",
        "Enabled",
        "Disable Date"
    ]

    for col, header in enumerate(locator_headers, start=1):

        cell = locator_sheet.cell(row=1, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center

   

    row = 2

    for item in data["subinventories"]:

        subinventory_sheet.cell(row=row, column=1).value = item["organizationCode"]
        subinventory_sheet.cell(row=row, column=2).value = item["organizationName"]
        subinventory_sheet.cell(row=row, column=3).value = item["subinventoryCode"]
        subinventory_sheet.cell(row=row, column=4).value = item["description"]
        subinventory_sheet.cell(row=row, column=5).value = item["locatorControlType"]
        subinventory_sheet.cell(row=row, column=6).value = item["assetType"]
        subinventory_sheet.cell(row=row, column=7).value = item["reservable"]
        subinventory_sheet.cell(row=row, column=8).value = item["nettable"]
        subinventory_sheet.cell(row=row, column=9).value = item["includeInATP"]
        subinventory_sheet.cell(row=row, column=10).value = item["defaultMaterialStatus"]
        subinventory_sheet.cell(row=row, column=11).value = item["trackableAsLPN"]
        subinventory_sheet.cell(row=row, column=12).value = item["disableDate"]

        row += 1

 

    row = 2

    for item in data["locators"]:

     locator_sheet.cell(row=row, column=1).value = item["organizationCode"]
     locator_sheet.cell(row=row, column=2).value = item["subinventoryCode"]
     locator_sheet.cell(row=row, column=3).value = item["locatorValue"]

 
     locator_sheet.cell(row=row, column=4).value = item["aisle"]
     locator_sheet.cell(row=row, column=5).value = item["row"]
     locator_sheet.cell(row=row, column=6).value = item["bin"]

     locator_sheet.cell(row=row, column=7).value = item["description"]
     locator_sheet.cell(row=row, column=8).value = item["locatorType"]
     locator_sheet.cell(row=row, column=9).value = item["materialStatus"]
     locator_sheet.cell(row=row, column=10).value = item["pickingSequence"]
     locator_sheet.cell(row=row, column=11).value = item["enabled"]
     locator_sheet.cell(row=row, column=12).value = item["disableDate"]

     row += 1
 
    for r in subinventory_sheet.iter_rows(
        min_row=1,
        max_row=subinventory_sheet.max_row,
        max_col=subinventory_sheet.max_column):

     for cell in r:
        cell.border = thin_border

    for row in subinventory_sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = center

    for row in range(2, subinventory_sheet.max_row + 1):

        for col in [7, 8, 9, 11]:

            cell = subinventory_sheet.cell(row=row, column=col)

            if cell.value == True:
                cell.fill = green_fill

            elif cell.value == False:
                cell.fill = red_fill

    for r in locator_sheet.iter_rows(
        min_row=1,
        max_row=locator_sheet.max_row,
        max_col=locator_sheet.max_column):
     
     for cell in r:
        cell.border = thin_border

     for row in locator_sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = center

    for row in range(2, locator_sheet.max_row + 1):

        cell = locator_sheet.cell(row=row, column=11)

        if cell.value == True:
            cell.fill = green_fill

        elif cell.value == False:
            cell.fill = red_fill

    subinventory_sheet.freeze_panes = "A2"
    locator_sheet.freeze_panes = "A2"

   

    subinventory_sheet.auto_filter.ref = subinventory_sheet.dimensions
    locator_sheet.auto_filter.ref = locator_sheet.dimensions

   

    for sheet in workbook.worksheets:

        for column_cells in sheet.columns:

            max_length = 0
            column = column_cells[0].column_letter

            for cell in column_cells:

                if cell.value is not None:
                    max_length = max(max_length, len(str(cell.value)))

            sheet.column_dimensions[column].width = max_length + 4

   



    if output_path is None:
        final_path = DEFAULT_OUTPUT_PATH

    else:
        normalized = output_path.strip()

        if normalized.lower().endswith(".xlsx"):
            final_path = normalized
        else:
            final_path = os.path.join(normalized, "Configuration_Workbook.xlsx")

    final_dir = os.path.dirname(final_path)

    if final_dir and not os.path.exists(final_dir):
        os.makedirs(final_dir, exist_ok=True)

    workbook.save(final_path)

    print("Workbook Created Successfully!")
    print("Saved to:", final_path)

    return final_path