from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_pymongo import PyMongo
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = "your_secret_key"

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["farmer_labour_platform"]

##++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

# Collections
admin_collection = db["admin"]
#admin_collection = mongo.db.admin
#contractors_collection = mongo.db.contractors

# Admin Registration
@app.route('/admin/register', methods=['GET', 'POST'])
def admin_register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        existing_admin = admin_collection.find_one({'email': email})
        if existing_admin:
            flash("Email already registered. Please log in.", "danger")
            return redirect(url_for('admin_register'))

        hashed_password = generate_password_hash(password)
        admin_collection.insert_one({'name': name, 'email': email, 'password': hashed_password})
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for('admin_login'))

    return render_template('admin_register.html')

# Admin Login
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        admin = admin_collection.find_one({'email': email})
        if admin and check_password_hash(admin['password'], password):
            session['admin_email'] = email
            flash(f"Welcome, {admin['name']}!", "success")
            return redirect(url_for('view_contractors'))
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for('admin_login'))

    return render_template('admin_login.html')

# Admin Logout
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_email', None)
    flash("Logged out successfully.", "info")
    return redirect(url_for('admin_login'))



# View Contractors (Admin Dashboard)
@app.route('/admin/contractors')
def view_contractors():
    if 'admin_email' not in session:
        flash("Please log in to access admin panel.", "danger")
        return redirect(url_for('admin_login'))

    contractors = contractors_collection.find()
    farmers = farmers_collection.find()
    services = services_collection.find()
    return render_template('admin_contractors.html', contractors=contractors,farmers=farmers,services=services)

# Delete Contractor
@app.route('/admin/delete_contractor/<contractor_id>', methods=['POST'])
def delete_contractor(contractor_id):
    if 'admin_email' not in session:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('admin_login'))

    contractors_collection.delete_one({'_id': ObjectId(contractor_id)})
    flash("Contractor removed successfully!", "success")
    return redirect(url_for('view_contractors'))
#delete farmer 
@app.route('/admin/delete_farmer/<farmer_id>', methods=['POST'])
def delete_farmer(farmer_id):
    if 'admin_email' not in session:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('admin_login'))

    farmers_collection.delete_one({'_id': ObjectId(farmer_id)})
    flash("Farmer removed successfully!", "success")
    return redirect(url_for('view_contractors'))
#delete service
@app.route('/admin/delete_service/<service_id>', methods=['POST'])
def delete_service(service_id):
    if 'admin_email' not in session:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('admin_login'))

    services_collection.delete_one({'_id': ObjectId(service_id)})
    flash("service removed successfully!", "success")
    return redirect(url_for('view_contractors'))

#######+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++




##+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++



farmers_collection = db["farmers"]

@app.route('/farmer/register', methods=['GET', 'POST'])
def farmer_register():
    if request.method == 'POST':
        # Get form data
        name = request.form['name']
        email = request.form['email']
        hashed_password = request.form['password']
        phone = request.form['phone']
        
        # Check if farmer already exists
        existing_farmer = farmers_collection.find_one({'email': email})
        if existing_farmer:
            flash("Email already registered. Please log in.", "error")
            return redirect(url_for('farmer_register'))
        
        # Insert farmer into the database
        farmers_collection.insert_one({
    'name': name,
    'email': email,
    'password': hashed_password,
    'phone': phone
})

        flash("Registration successful. Please log in.", "success")
        return redirect(url_for('farmer_login'))
    
    return render_template('farmer_register.html')

@app.route('/farmer/login', methods=['GET', 'POST'])
def farmer_login():
    if request.method == 'POST':
        # Get form data
        email = request.form['email']
        password = request.form['password']
        
        # Authenticate farmer
        farmer = farmers_collection.find_one({'email': email, 'password': password})
        if farmer:
            flash(f"Welcome, {farmer['name']}!", "success")
            return redirect(url_for('view_services'))#.....................
        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for('farmer_login'))
    
    return render_template('farmer_login.html')

contractors_collection = db["contractors"]

@app.route('/contractor/register', methods=['GET', 'POST'])
def contractor_register():
    if request.method == 'POST':
        # Get form data
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']

        # Check if contractor already exists
        existing_contractor = contractors_collection.find_one({'email': email})
        if existing_contractor:
            flash("Email already registered. Please log in.", "error")
            return redirect(url_for('contractor_register'))

        # Insert contractor into the database
        contractors_collection.insert_one({
            'name': name,
            'email': email,
            'password': password,
            'phone': phone
        })
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for('contractor_login'))

    return render_template('contractor_register.html')


@app.route('/contractor/login', methods=['GET', 'POST'])
def contractor_login():
    if request.method == 'POST':
        # Get form data
        email = request.form['email']
        password = request.form['password']

        # Authenticate contractor
        contractor = contractors_collection.find_one({'email': email, 'password': password})
        if contractor:
            flash(f"Welcome, {contractor['name']}!", "success")
            return redirect(url_for('post_service'))#......................
        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for('contractor_login'))

    return render_template('contractor_login.html')

services_collection = db["services"]

@app.route('/contractor/post_service', methods=['GET', 'POST'])
def post_service():
    if request.method == 'POST':
        # Get form data
        contractor_email = request.form['contractor_email']
        service_name = request.form['service_name']
        description = request.form['description']
        LabourDIS = request.form['LabourDIS']
        price = request.form['price']
        contact = request.form['contact']
        availability = request.form['availability']

        # Find the contractor by email
        contractor = contractors_collection.find_one({'email': contractor_email})
        if not contractor:
            flash("Contractor email not found. Please log in.", "error")
            return redirect(url_for('post_service'))

        # Insert the service into the database
        services_collection.insert_one({
            'contractor_id': contractor['_id'],
            'contractor_name': contractor['name'],
            'service_name': service_name,
            'description': description,
            'LabourDIS':LabourDIS,
            'price': price,
            'contact': contact,
            'availability': availability
        })

        flash("Service posted successfully!", "success")
        return redirect(url_for('home'))

    return render_template('post_service.html')

bookings_collection = db["bookings"]

@app.route('/services', methods=['GET'])
def view_services():
    # Fetch all services from the database
    services = list(services_collection.find())
    return render_template('view_services.html', services=services)


@app.route('/book_service/<service_id>', methods=['POST'])
def book_service(service_id):
    # Find the service by its ID
    service = services_collection.find_one({'_id': ObjectId(service_id)})
    if not service:
        flash("Service not found.", "error")
        return redirect(url_for('view_services'))

    # Get farmer details from the form
    farmer_email = request.form['farmer_email']

    # Find the farmer by email
    farmer = farmers_collection.find_one({'email': farmer_email})
    if not farmer:
        flash("Farmer email not found. Please log in.", "error")
        return redirect(url_for('view_services'))

    # Save the booking in the database
    bookings_collection.insert_one({
        'service_id': service_id,
        'service_name': service['service_name'],
        'contractor_name': service['contractor_name'],
        'farmer_id': farmer['_id'],
        'farmer_name': farmer['name'],
        'status': 'Booked'
    })

    flash("Service booked successfully!", "success")
    return redirect(url_for('view_services'))

@app.route('/farmer/booked_services', methods=['GET', 'POST'])
def view_booked_services():
    if request.method == 'POST':
        # Get farmer email from the form
        farmer_email = request.form['farmer_email']

        # Find the farmer by email
        farmer = farmers_collection.find_one({'email': farmer_email})
        if not farmer:
            flash("Farmer email not found. Please log in.", "error")
            return redirect(url_for('view_booked_services'))

        # Retrieve bookings for the farmer
        bookings = list(bookings_collection.find({'farmer_id': farmer['_id']}))
        return render_template('booked_services.html', bookings=bookings, farmer_name=farmer['name'])

    return render_template('view_booked_services.html')

@app.route('/cancel_booking/<booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    # Find the booking by its ID
    booking = bookings_collection.find_one({'_id': ObjectId(booking_id)})
    if not booking:
        flash("Booking not found.", "error") 
        return redirect(url_for('booked_services'))

    # Remove the booking from the database
    bookings_collection.delete_one({'_id': ObjectId(booking_id)})
    
    flash("Booking canceled successfully!", "success")
    return redirect(url_for('view_booked_services'))


#....................................................
#......................................................

@app.route('/')
def home():
    return render_template('home.html')

    
    #....................................
    #.....................................

if __name__ == '__main__':
    app.run(debug=True)
