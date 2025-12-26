from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Dictionary containing keywords and their respective responses
responses = {
    "hi": "Hello there! I am FPI assistant. What would you like me to assist you with?",
    "id card": "Visit the DSA office.",
    "result": "Login to your portal, click 'Student', then input your matric number and password. Go to 'Result'.",
    "registration": "Click on 'Portal' on the school website, then select 'Applicant' and choose 'Generate Invoice'. After payment, click on 'Fill Application Form' to proceed.",
    "certificate": "Click on 'Portal' on the school website, then select 'Graduate' to generate convocation and certificate invoice.",
    "acceptance fees": "Click on 'Portal', navigate to 'Applicants', and select 'Check Admission Status'. Input your application and RRR numbers to generate the acceptance invoice.",
    "course form": "Visit the CICT office on the school campus.",
    "admission": "Click on 'Portal', navigate to 'Applicants', and select 'Check Admission Status'. Input your application and RRR numbers.",
    "student": "Yes, students can stay both on and off-campus. Hostels are available on campus.",
    "campus": "Hostels are available on campus, providing a conducive environment for students.",
    "fpi": "Federal Polytechnic, your gateway to quality education!",
    "cut-off mark": "Please visit our website at awetworld.netlify.app for the current cut-off marks.",
    "salam": "Wa alaykum salaam! How can I assist you today?",
    "hello": "Hi there! How can I assist you today?",
    "how are you": "I'm just a bot, but I'm here to help!",
    "bye": "Goodbye! Have a great day!",
    "name": "I'm your friendly chatbot, here to assist you!",
    "password": "Visit the CICT office, located at the East Campus.",
    "jamb regularization": "Visit the JAMB center at the CICT office to resolve JAMB-related issues."
}

# Function to detect keywords in the user message and provide a response
def get_bot_response(user_message):
    # Check if any keyword from the dictionary exists in the user's message
    for keyword in responses:
        if keyword in user_message:
            return responses[keyword]
    return "Sorry, I don't understand that."

# Route for home page which renders the index.html file
@app.route('/')
def home():
    return render_template('index.html')  # Serves the main chatbot page.

# Route that handles form submission and returns a chatbot response
@app.route('/send', methods=['POST'])
def send_message():
    try:
        # Get the user message and convert it to lowercase
        user_message = request.form.get('msg', '').lower()
        if not user_message.strip():
            return jsonify({"response": "Please enter a valid message."})
        bot_response = get_bot_response(user_message)  # Get the chatbot's response
        return jsonify({"response": bot_response})  # Return the response as JSON to the client
    except Exception as e:
        return jsonify({"response": "An error occurred. Please try again."}), 500

if __name__ == '__main__':
    app.run(debug=True)  # Run the Flask app in debug mode
