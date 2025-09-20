from flask import Flask, flash, request, render_template, redirect, url_for
import mysql.connector
from werkzeug import Response

app = Flask(__name__)
app.secret_key = "112233"  # kuch bhi random strong string daal do

db_config= {
    'host':'localhost',
    'user':'root',
    'password':'raziq12@',
    'database':'work'
}
# route for home page

@app.route('/')
def home():
    return render_template('loginpage.html')

# route for homepage    
@app.route('/homepage' , methods=['GET', 'POST'])
def homepage(): 
    return render_template('homepage.html')

# route for loginpage
@app.route('/loginpage', methods=['GET', 'POST'])
def loginpage():
    message = None
    message_type = None

    if request.method == 'POST':
        username = request.form.get('id')
        password = request.form.get('password')

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True, buffered=True)  # <--- buffered

            cursor.execute(
                "SELECT * FROM login WHERE username = %s AND password = %s",
                (username, password)
            )
            existing_user = cursor.fetchone()

            if existing_user:
                return redirect(url_for('homepage'))  # bas next screen open
            else:
                message = "Invalid username or password!"
                message_type = "error"
                return render_template('loginpage.html', message=message, message_type=message_type)

        except Exception as e:
            message = f"Error: {e}"
            message_type = "error"
            return render_template('loginpage.html', message=message, message_type=message_type)
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template('loginpage.html', message=message, message_type=message_type)



# route for Register

@app.route('/register', methods=['GET', 'POST'])
def register():
    message = None
    message_type = None

    if request.method == 'POST':
        username = request.form.get('fullname')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm')

        if password != confirm:
            message = "Passwords do not match!"
            message_type = "error"
            return render_template("register.html", message=message, message_type=message_type)

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()

            # Insert into register table
            cursor.execute(
                "INSERT INTO register (username, email, password, confirm_password) VALUES (%s, %s, %s, %s)",
                (username, email, password, confirm)
            )

            # Also insert into login table (for login check)
            cursor.execute(
                "INSERT INTO login (username, password) VALUES (%s, %s)",
                (username, password)
            )

            conn.commit()
            message = "Registration successful! Please login."
            message_type = "success"

        except Exception as e:
            message = f"Error: {e}"
            message_type = "error"
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("register.html", message=message, message_type=message_type)


# route for tenderform page

@app.route('/tenderform', methods=['GET', 'POST'])
def tenderform():
    conn = None
    cursor = None
    regions = []
    sections = []

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Load regions and sections for dropdowns
        cursor.execute("SELECT region_id, title FROM regions")
        regions = cursor.fetchall()

        cursor.execute("SELECT section_id, title FROM section")
        sections = cursor.fetchall()

        if request.method == 'POST':
            Title = request.form.get('title')
            region_id = request.form.get('headquarters')   # Dropdown
            section_id = request.form.get('mis')           # Dropdown
            Uploading_Date = request.form.get('uploading_date')
            Closing_date = request.form.get('closing_date')
            ppra_uploading_date = request.form.get('ppra_uploading_date')
            ppra_closing_date = request.form.get('ppra_closing_date')
            ts_no = request.form.get('ts_no')
            ts_link = request.form.get('ts_link')
            Amount = request.form.get('amount')
            Memo_No = request.form.get('memo_no')
            Memo_Date = request.form.get('memo_date')
            PR_Memo_No = request.form.get('pr_memo_no')
            PR_Memo_Date = request.form.get('pr_memo_date')
            Cheque_No = request.form.get('cheque_no')
            Cheque_Date = request.form.get('cheque_date')

            # Get region name and section name from DB using IDs
            cursor.execute("SELECT title FROM regions WHERE region_id = %s", (region_id,))
            region_row = cursor.fetchone()
            region_name = region_row['title'] if region_row else None

            cursor.execute("SELECT title FROM section WHERE section_id = %s", (section_id,))
            section_row = cursor.fetchone()
            section_name = section_row['title'] if section_row else None

            # Insert into DB (16 columns)
            cursor.execute("""
                INSERT INTO tenderform 
                (title, section, region, uploding_date, closing_date, 
                 PPRA_uploding_date, PPRA_closing_date, ts_no, ts_link, amount,
                 memo_no, memo_date, pr_memo_no, pr_memo_date, cheque_no, cheque_date)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                Title, section_name, region_name, Uploading_Date, Closing_date,
                ppra_uploading_date, ppra_closing_date, ts_no, ts_link, Amount,
                Memo_No, Memo_Date, PR_Memo_No, PR_Memo_Date, Cheque_No, Cheque_Date
            ))

            conn.commit()
            flash("Tender form submitted successfully!", "success")
            return redirect(url_for('tenderform'))   # ✅ Redirect after submit

    except Exception as e:
        flash(f"An error occurred: {e}", "error")

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        'tenderform.html',
        regions=regions,
        sections=sections
    )

# Route for create tenderform CSV

@app.route('/export_tenderform_data')
def export_tenderform_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Fetch all tenderform records (columns match DB)
        cursor.execute("""
            SELECT tender_id, title, section, region, uploding_date, closing_date, 
                   PPRA_uploding_date, PPRA_closing_date, ts_no, ts_link, Amount,
                   Memo_No, Memo_date, PR_Memo_No, PR_Memo_Date, Cheque_No, Cheque_date
            FROM tenderform
            ORDER BY tender_id DESC
        """)
        records = cursor.fetchall()

    except Exception as e:
        print("Error fetching tenderform records:", e)
        records = []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # ✅ Prepare CSV header same as DB columns
    header = [
        "tender_id", "title", "section", "region", "uploding_date", "closing_date",
        "PPRA_uploding_date", "PPRA_closing_date", "ts_no", "ts_link", "Amount",
        "Memo_No", "Memo_date", "PR_Memo_No", "PR_Memo_Date", "Cheque_No", "Cheque_date"
    ]

    # ✅ Build CSV content
    output = ",".join(header) + "\n"
    for r in records:
        row = [str(r.get(col, "")) for col in header]
        output += ",".join(row) + "\n"

    # ✅ Send CSV as downloadable file
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=tenderform.csv"}
    )

# Show serch tenderform
                           
@app.route('/tender_list')
def tender_list():
    search = request.args.get('search', '')

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    if search:
        cursor.execute("""
            SELECT * FROM tenderform
            WHERE title LIKE %s
            ORDER BY tender_id DESC
        """, ('%' + search + '%',))
    else:
        cursor.execute("SELECT * FROM tenderform ORDER BY tender_id DESC")

    repair_data = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('tenderform_list.html', repair_data=repair_data)


# Show All tenderform

@app.route('/tenderform_list')
def tenderform_list():
    conn = None
    cursor = None
    repair_data = []
    success = request.args.get("success")
    error = request.args.get("error")

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tenderform")
        repair_data = cursor.fetchall()
    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('tenderform_list.html', repair_data=repair_data, success=success, error=error)

# Edit tenderform

@app.route('/edit_tender/<int:tender_id>', methods=['GET', 'POST'])
def edit_tender(tender_id):
    conn = None
    cursor = None
    error = None
    success = None
    tender = None
    regions = []
    sections = []

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Fetch regions and sections for dropdown
        cursor.execute("SELECT title FROM regions")
        regions = cursor.fetchall()

        cursor.execute("SELECT title FROM section")
        sections = cursor.fetchall()

        # Fetch specific tender data
        cursor.execute("SELECT * FROM tenderform WHERE tender_id = %s", (tender_id,))
        tender = cursor.fetchone()

        if not tender:
            error = "Tender not found."
            return render_template(
                "edit_tender.html",
                error=error, success=None,
                tender=None, regions=regions, sections=sections
            )

        if request.method == "POST":
            # Get form data
            Title = request.form.get("title")
            Region_Name = request.form.get("headquarters")  # dropdown value
            Section_Name = request.form.get("mis")          # dropdown value
            Uploading_Date = request.form.get("uploading_date")
            Closing_date = request.form.get("closing_date")
            PPRA_Uploading_Date = request.form.get("ppra_uploading_date")
            PPRA_Closing_Date = request.form.get("ppra_closing_date")
            Ts_no = request.form.get("ts_no")
            Ts_link = request.form.get("ts_link")
            Amount = request.form.get("amount")
            Memo_No = request.form.get("memo_no")
            Memo_date = request.form.get("memo_date")
            PR_Memo_No = request.form.get("pr_memo_no")
            PR_Memo_Date = request.form.get("pr_memo_date")
            Cheque_No = request.form.get("cheque_no")
            Cheque_date = request.form.get("cheque_date")

            # Update query (only names, not IDs)
            cursor.execute("""
                UPDATE tenderform 
                SET title=%s, region=%s, section=%s,
                    uploding_date=%s, closing_date=%s,
                    PPRA_uploding_date=%s, PPRA_closing_date=%s,
                    ts_no=%s, ts_link=%s, Amount=%s, Memo_No=%s, Memo_date=%s,
                    PR_Memo_No=%s, PR_Memo_Date=%s, Cheque_No=%s, Cheque_date=%s
                WHERE tender_id=%s
            """, (
                Title, Region_Name, Section_Name,
                Uploading_Date, Closing_date, PPRA_Uploading_Date, PPRA_Closing_Date,
                Ts_no, Ts_link, Amount, Memo_No, Memo_date,
                PR_Memo_No, PR_Memo_Date, Cheque_No, Cheque_date,
                tender_id
            ))
            
            conn.commit()
            success = "Tender updated successfully."

            # Refresh updated data
            cursor.execute("SELECT * FROM tenderform WHERE tender_id = %s", (tender_id,))
            tender = cursor.fetchone()

    except Exception as e:
        error = f"Error: {e}"

    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return render_template(
        "edit_tender.html",
        tender=tender, regions=regions, sections=sections,
        success=success, error=error
    )



# Delete tenderform

@app.route('/delete_tender/<int:tender_id>', methods=['GET'])
def delete_tender(tender_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tenderform WHERE tender_id = %s", (tender_id,))
        conn.commit()
        flash("Tender deleted successfully!", "success")
    except Exception as e:
        flash(f"An error occurred while deleting tender: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return redirect(url_for('tenderform_list'))

# route for tender form detail page

@app.route('/tenderform_detail/<int:tender_id>')
def tenderform_detail(tender_id):
    conn = None
    cursor = None
    tender_data = None
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Fetch specific tender detail
        cursor.execute("""
            SELECT t.tender_id, t.title, t.section, t.region,
                   t.uploding_date, t.closing_date, 
                   t.PPRA_uploding_date, t.PPRA_closing_date,
                   t.ts_no, t.ts_link, t.Amount,
                   t.Memo_No, t.Memo_date,
                   t.PR_Memo_No, t.PR_Memo_Date,
                   t.Cheque_No, t.Cheque_date
            FROM tenderform t
            WHERE t.tender_id = %s
        """, (tender_id,))
        tender_data = cursor.fetchone()

    except Exception as e:
        print("Error:", e)
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    if not tender_data:
        flash("Tender not found", "error")
        return redirect(url_for('tenderform_list'))

    return render_template("tenderform_detail.html", tender=tender_data)


# route for regionsform page


@app.route('/regionsform', methods=['GET', 'POST'])
def region():
    if request.method == 'POST':
        Title = request.form.get('title')
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO regions (title) VALUES (%s)", (Title,))
            conn.commit()
            flash("Region Data Submitted Successfully", "success")
            return redirect(url_for('region'))   # ✅ Redirect after submit
        except Exception as e:
            flash(f"An error occurred: {e}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template('regionsform.html')


# Route for create regionsform CSV

@app.route('/export_regionsform_data')
def export_regionsform_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Fetch all regions records in correct order
        cursor.execute("""
            SELECT region_id, title
            FROM regions
            ORDER BY region_id DESC
        """)
        records = cursor.fetchall()

    except Exception as e:
        print("Error fetching regions records:", e)
        records = []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # ✅ CSV header
    header = ["region_id", "title"]

    # ✅ Build CSV content
    output = ",".join(header) + "\n"
    for r in records:
        row = [str(r.get("region_id", "")), str(r.get("title", ""))]
        output += ",".join(row) + "\n"

    # ✅ Send CSV as downloadable file
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=regionsform.csv"}
    )



# Show All Regions

@app.route('/regionsform_list')
def regionsform_list():
    conn = None
    cursor = None
    repair_data = []
    success = request.args.get("success")
    error = request.args.get("error")

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM regions")
        repair_data = cursor.fetchall()
    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('regionsform_list.html', repair_data=repair_data, success=success, error=error)

# Edit Region

@app.route('/edit_region/<int:region_id>', methods=['GET', 'POST'])
def edit_region(region_id):
    conn = None
    cursor = None
    success = None
    error = None
    region_data = None

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            new_title = request.form.get('title')

            cursor.execute("""
                UPDATE regions
                SET title = %s
                WHERE region_id = %s
            """, (new_title, region_id))
            conn.commit()

            success = "Region updated successfully!"

        # Always fetch fresh record after update or for initial GET
        cursor.execute("SELECT * FROM regions WHERE region_id = %s", (region_id,))
        region_data = cursor.fetchone()

    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        'edit_region.html',
        region=region_data,
        success=success,
        error=error
    )


# Delete Region

@app.route('/delete_region/<int:region_id>', methods=['GET'])
def delete_region(region_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM regions WHERE region_id = %s", (region_id,))
        conn.commit()
        flash("Region deleted successfully!", "success")
    except Exception as e:
        flash(f"An error occurred while deleting: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    
    return redirect(url_for('regionsform_list'))



# route for sectionform page

@app.route('/sectionform', methods=['GET', 'POST'])
def section_form_page():
    if request.method == 'POST':
        title = request.form.get('title')
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO section (title) VALUES (%s)", (title,))
            conn.commit()
            flash("Section Data Submitted Successfully", "success")
            return redirect(url_for('section_form_page'))   # ✅ Redirect after submit
        except Exception as e:
            flash(f"An error occurred: {e}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template('sectionform.html')

# Route for create sectionform CSV

@app.route('/export_sectionform_data')
def export_sectionform_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Fetch all section records in correct order
        cursor.execute("""
            SELECT section_id, title
            FROM section
            ORDER BY section_id DESC
        """)
        records = cursor.fetchall()

    except Exception as e:
        print("Error fetching section records:", e)
        records = []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # ✅ CSV header
    header = ["section_id", "title"]

    # ✅ Build CSV content
    output = ",".join(header) + "\n"
    for r in records:
        row = [str(r.get("section_id", "")), str(r.get("title", ""))]
        output += ",".join(row) + "\n"

    # ✅ Send CSV as downloadable file
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=sectionform.csv"}
    )

# Show All section

@app.route('/sectionform_list')
def sectionform_list():
    conn = None
    cursor = None
    repair_data = []
    success = request.args.get("success")
    error = request.args.get("error")

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM section")
        repair_data = cursor.fetchall()
    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('sectionform_list.html', repair_data=repair_data, success=success, error=error)

# Edit Section
@app.route('/edit_section/<int:section_id>', methods=['GET', 'POST'])
def edit_section(section_id):
    conn = None
    cursor = None
    success = None
    error = None
    section_data = None

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            new_title = request.form.get('title')

            cursor.execute("""
                UPDATE section
                SET title = %s
                WHERE section_id = %s
            """, (new_title, section_id))
            conn.commit()

            success = "Section updated successfully!"

        # Har case me fresh record fetch karo
        cursor.execute("SELECT * FROM section WHERE section_id = %s", (section_id,))
        section_data = cursor.fetchone()

    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        'edit_section.html',
        section=section_data,
        success=success,
        error=error
    )


# Delete section

@app.route('/delete_section/<int:section_id>', methods=['GET'])
def delete_section(section_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM section WHERE section_id = %s", (section_id,))
        conn.commit()
        flash("Section deleted successfully!", "success")
    except Exception as e:
        flash(f"An error occurred while deleting section: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return redirect(url_for('sectionform_list'))


# route for tbl_tender_d_type page

@app.route('/tbl_tender_d_type', methods=['GET', 'POST'])
def tbl_tender_d_details():
    if request.method == 'POST':
        Title = request.form.get('title')

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            # Column names exactly as in your DB
            cursor.execute("""
                INSERT INTO TBL_Tender_D_type
                (title)
                VALUES (%s)
            """, (Title,))
            conn.commit()
            flash("TBL Tender D Type data submitted successfully", "success")
            return redirect(url_for('tbl_tender_d_details'))  # Redirect to clear POST
        except Exception as e:
            flash(f"An error occurred: {e}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    return render_template('tbl_tender_d_type.html')

# Route for create TBL_Tender_D_type CSV

@app.route('/export_tender_d_type_data')
def export_tender_d_type_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Fetch all TBL_Tender_D_type records in correct order
        cursor.execute("""
            SELECT tdt_id, title
            FROM TBL_Tender_D_type
            ORDER BY tdt_id DESC
        """)
        records = cursor.fetchall()

    except Exception as e:
        print("Error fetching TBL_Tender_D_type records:", e)
        records = []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # ✅ CSV header
    header = ["tdt_id", "title"]

    # ✅ Build CSV content
    output = ",".join(header) + "\n"
    for r in records:
        row = [str(r.get("tdt_id", "")), str(r.get("title", ""))]
        output += ",".join(row) + "\n"

    # ✅ Send CSV as downloadable file
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=tbl_tender_d_type.csv"}
    )

# Show All TBL_Tender_D_type

@app.route('/tbl_tender_d_type_list')
def tbl_tender_d_type_list():
    conn = None
    cursor = None
    repair_data = []
    success = request.args.get("success")
    error = request.args.get("error")

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM TBL_Tender_D_type")
        repair_data = cursor.fetchall()
    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('tbl_tender_d_type_list.html', repair_data=repair_data, success=success, error=error)

# Edit TBL_Tender_D_type

@app.route('/edit_tdt/<int:tdt_id>', methods=['GET', 'POST'])
def edit_tdt(tdt_id):
    conn = None
    cursor = None
    success = None
    error = None
    tdt_data = None

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            new_title = request.form.get('title')

            cursor.execute("""
                UPDATE TBL_Tender_D_type
                SET title = %s
                WHERE tdt_id = %s
            """, (new_title, tdt_id))
            conn.commit()

            success = "Tender D Type updated successfully!"

        # Har case me latest record fetch
        cursor.execute("SELECT * FROM TBL_Tender_D_type WHERE tdt_id = %s", (tdt_id,))
        tdt_data = cursor.fetchone()

    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        'edit_tdt.html',
        tbl_tender_d_type=tdt_data,
        success=success,
        error=error
    )


# Delete TBL_Tender_D_type

@app.route('/delete_tdt/<int:tdt_id>', methods=['GET'])
def delete_tdt(tdt_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM TBL_Tender_D_type WHERE tdt_id = %s", (tdt_id,))
        conn.commit()
        flash("Tender D Type deleted successfully!", "success")
    except Exception as e:
        flash(f"An error occurred while deleting: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    
    return redirect(url_for('tbl_tender_d_type_list'))


# route for tender_detail_form page

@app.route('/tender_detail_form', methods=['GET', 'POST'])
def tender_detail_form():
    conn = None
    cursor = None
    tender_types = []

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Get tender types for dropdown
        cursor.execute("SELECT title FROM TBL_Tender_D_type")
        tender_types = cursor.fetchall()

        if request.method == 'POST':
            Title = request.form.get('title')   # dropdown se title
            Uploding_Date = request.form.get('uploding_date')
            Closing_Date = request.form.get('closing_date')
            PPRA_Uploding_Date = request.form.get('PPRA_uploding_date')
            PPRA_Closing_Date = request.form.get('PPRA_closing_date')
            Ev_pcn_no = request.form.get('Ev_pcn_no')
            Ev_pcn_Link = request.form.get('Ev_pcn_Link')
            Amount = request.form.get('Amount')
            Memo_No = request.form.get('Memo_No')
            Memo_Date = request.form.get('Memo_date')
            PR_Memo_No = request.form.get('PR_Memo_No')
            PR_Memo_Date = request.form.get('PR_Memo_Date')
            Cheque_No = request.form.get('Cheque_No')
            Cheque_Date = request.form.get('Cheque_date')

            # ✅ Insert into DB
            cursor.execute("""
                INSERT INTO TBL_Tender_Detail 
                (title, uploding_date, closing_date, PPRA_uploding_date, PPRA_closing_date,
                 Ev_pcn_no, Ev_pcn_Link, Amount, Memo_No, Memo_date,
                 PR_Memo_No, PR_Memo_Date, Cheque_No, Cheque_date)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                Title, Uploding_Date, Closing_Date, PPRA_Uploding_Date, PPRA_Closing_Date,
                Ev_pcn_no, Ev_pcn_Link, Amount, Memo_No, Memo_Date,
                PR_Memo_No, PR_Memo_Date, Cheque_No, Cheque_Date
            ))

            conn.commit()
            flash("Tender detail submitted successfully!", "success")
            return redirect(url_for('tender_detail_form'))   # ✅ Redirect after submit

    except Exception as e:
        flash(f"An error occurred: {e}", "error")

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        "tender_detail_form.html",
        tender_types=tender_types
    )


# Route for create TBL_Tender_Detail CSV

@app.route('/export_TBL_Tender_Detail_data')
def export_TBL_Tender_Detail_data():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Fetch all TBL_Tender_Detail records (columns match DB)
        cursor.execute("""
            SELECT td_id, title, ts_no, uploding_date, closing_date, PPRA_uploding_date, 
                    PPRA_closing_date, Ev_pcn_no, Ev_pcn_Link, Amount, 
                    Memo_No, Memo_date, PR_Memo_No, PR_Memo_Date, Cheque_No, Cheque_date
            FROM TBL_Tender_Detail
            ORDER BY td_id DESC
        """)
        records = cursor.fetchall()

    except Exception as e:
        print("Error fetching TBL_Tender_Detail records:", e)
        records = []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # ✅ Prepare CSV header same as DB columns
    header = [
        "td_id", "title", "ts_no", "uploding_date", "closing_date",
        "PPRA_uploding_date", "PPRA_closing_date", "Ev_pcn_no", "Ev_pcn_Link", "Amount",
        "Memo_No", "Memo_date", "PR_Memo_No", "PR_Memo_Date", "Cheque_No", "Cheque_date"
    ]

    # ✅ Build CSV content
    output = ",".join(header) + "\n"
    for r in records:
        row = [str(r.get(col, "")) for col in header]
        output += ",".join(row) + "\n"

    # ✅ Send CSV as downloadable file
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=TBL_Tender_Detail.csv"}
    )


# Show serch TBL_Tender_Detail

@app.route('/TBL_Tender_Detail_List')
def TBL_Tender_Detail_List_serch():
    search = request.args.get('search', '')

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    if search:
        cursor.execute("""
            SELECT * FROM TBL_Tender_Detail
            WHERE title LIKE %s
            ORDER BY td_id DESC
        """, ('%' + search + '%',))
    else:
        cursor.execute("SELECT * FROM TBL_Tender_Detail ORDER BY td_id DESC")

    tender_data = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('TBL_Tender_Detail_List.html', tender_data=tender_data)


# Show All TBL_Tender_Detail

@app.route('/TBL_Tender_Detail_List')
def TBL_Tender_Detail_List():
    conn = None
    cursor = None
    repair_data = []
    success = request.args.get("success")
    error = request.args.get("error")

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM TBL_Tender_Detail")
        repair_data = cursor.fetchall()
    except Exception as e:
        error = f"An error occurred: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('TBL_Tender_Detail_List.html', repair_data=repair_data, success=success, error=error)


# Edit TBL_Tender_Detail
@app.route('/edit_tender_detail/<int:td_id>', methods=['GET', 'POST'])
def edit_tender_detail(td_id):
    conn = None
    cursor = None
    error = None
    success = None
    tender_detail = None
    tender_types = []
    tenders = []

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # ✅ Fetch tender types for dropdown (id + title)
        cursor.execute("SELECT title FROM TBL_Tender_D_type")
        tender_types = cursor.fetchall()

        # Fetch current tender detail
        cursor.execute("SELECT * FROM TBL_Tender_Detail WHERE td_id = %s", (td_id,))
        tender_detail = cursor.fetchone()
        if not tender_detail:
            error = "Tender detail not found."
            return render_template(
                "edit_tender_detail.html",
                error=error, success=None,
                td_id=td_id,
                tender_detail=None,
                tender_types=tender_types,
                tenders=tenders
            )

        if request.method == 'POST':
            # Get form data
            tdt_id = request.form.get('tdt_id')   # dropdown se title
            uploading_date = request.form.get('uploading_date')
            closing_date = request.form.get('closing_date')
            ppra_uploading_date = request.form.get('ppra_uploading_date')
            ppra_closing_date = request.form.get('ppra_closing_date')
            Ev_pcn_no = request.form.get('Ev_pcn_no')
            Ev_pcn_link = request.form.get('Ev_pcn_link')
            amount = request.form.get('amount')
            memo_no = request.form.get('memo_no')
            memo_date = request.form.get('memo_date')
            pr_memo_no = request.form.get('pr_memo_no')
            pr_memo_date = request.form.get('pr_memo_date')
            cheque_no = request.form.get('cheque_no')
            cheque_date = request.form.get('cheque_date')

            # Update query
            update_query = """
                UPDATE TBL_Tender_Detail
                SET title=%s, uploding_date=%s, closing_date=%s,
                    PPRA_uploding_date=%s, PPRA_closing_date=%s,
                    Ev_pcn_no=%s, Ev_pcn_Link=%s, Amount=%s,
                    Memo_No=%s, Memo_date=%s,
                    PR_Memo_No=%s, PR_Memo_Date=%s,
                    Cheque_No=%s, Cheque_date=%s
                WHERE td_id=%s
            """
            cursor.execute(update_query, (
                tdt_id, uploading_date, closing_date,
                ppra_uploading_date, ppra_closing_date,
                Ev_pcn_no, Ev_pcn_link, amount,
                memo_no, memo_date,
                pr_memo_no, pr_memo_date,
                cheque_no, cheque_date,
                td_id
            ))
            conn.commit()
            success = "Tender detail updated successfully."

            # Refresh updated data
            cursor.execute("SELECT * FROM TBL_Tender_Detail WHERE td_id = %s", (td_id,))
            tender_detail = cursor.fetchone()

    except mysql.connector.Error as e:
        error = f"An error occurred: {e}"

    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return render_template(
        "edit_tender_detail.html",
        td_id=td_id,
        tender_detail=tender_detail,
        tender_types=tender_types,
        tenders=tenders,
        success=success,
        error=error
    )



# Delete Tender detail

@app.route('/delete_tender_detail/<int:td_id>', methods=['GET'])
def delete_tender_detail(td_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM TBL_Tender_Detail WHERE td_id = %s", (td_id,))
        conn.commit()
        flash("Tender Detail deleted successfully!", "success")
    except Exception as e:
        flash(f"An error occurred while deleting : {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    
    return redirect(url_for('TBL_Tender_Detail_List'))

# route for tender detail view page

@app.route('/tender_detail/<int:td_id>')
def tender_detail(td_id):
    conn = None
    cursor = None
    tender_data = None
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Fetch specific tender detail (same fields as before)
        cursor.execute("""
            SELECT td_id, title, uploding_date, closing_date,
                   PPRA_uploding_date, PPRA_closing_date,
                   Ev_pcn_no, Ev_pcn_Link, Amount,
                   Memo_No, Memo_date, PR_Memo_No, PR_Memo_Date,
                   Cheque_No, Cheque_date
            FROM TBL_Tender_Detail
            WHERE td_id = %s
        """, (td_id,))
        tender_data = cursor.fetchone()

    except Exception as e:
        print("Error:", e)

    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    if not tender_data:
        flash("Tender not found", "error")
        return redirect(url_for('TBL_Tender_Detail_List'))

    return render_template("tender_detail.html", tender=tender_data)


if __name__ == '__main__':
    # app.run(host="192.168.100.23", debug=True, port=5500)
    app.run(debug=True , port=5500)