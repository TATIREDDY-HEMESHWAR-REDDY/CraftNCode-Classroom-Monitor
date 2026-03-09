import speech_recognition as sr
import re
import matplotlib.pyplot as plt

# Curriculum topics and keywords with subtopics
curriculum = {
    "Introduction to Datatypes": {
        "subtopics": ["data types", "int", "float", "char", "string"]
    },
    "Control Structures": {
        "subtopics": ["if", "else", "loops", "for loop", "while", "switch"]
    },
    "Functions": {
        "subtopics": ["function", "return", "parameters", "arguments", "call"]
    }
}

# Initialize Speech Recognition
recognizer = sr.Recognizer()

# Function to preprocess speech text using regular expressions
def preprocess_text(text):
    text = text.lower()  # Convert to lowercase for case-insensitive matching
    return re.findall(r'\b\w+\b', text)  # Tokenize by words (ignores non-alphanumeric)

# Function to analyze speech and detect curriculum adherence
def analyze_speech_for_curriculum_adherence(audio_text):
    cleaned_text = preprocess_text(audio_text)
    covered_subtopics = set()

    # Check if the subtopics in the curriculum appear in the speech
    for topic, details in curriculum.items():
        subtopics = details["subtopics"]
        for subtopic in subtopics:
            # Match subtopics as phrases using word matching
            if any(word in cleaned_text for word in subtopic.split()):
                covered_subtopics.add(subtopic)

    return list(covered_subtopics)  # Return as a list of unique subtopics

# Function to generate a pie chart for curriculum completion including subtopics
def generate_pie_chart(covered_subtopics):
    # Flatten the curriculum into a list of all subtopics
    all_subtopics = [sub for details in curriculum.values() for sub in details["subtopics"]]
    
    total_subtopics = len(all_subtopics)
    covered = len(covered_subtopics)
    pending = total_subtopics - covered
    
    # Data for the pie chart
    labels = ['Covered', 'Pending']
    sizes = [covered, pending]
    colors = ['#66b3ff', '#ff9999']
    
    # Plotting the pie chart
    plt.figure(figsize=(6, 6))
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=140)
    plt.title('Curriculum Completion (Including Subtopics)')
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.

    # Display pending details below the chart
    pending_details = []
    for topic, details in curriculum.items():
        subtopics = details["subtopics"]
        covered_subtopics_in_topic = [sub for sub in subtopics if sub in covered_subtopics]
        remaining_subtopics = [sub for sub in subtopics if sub not in covered_subtopics]
        
        if not covered_subtopics_in_topic:
            pending_details.append(f"{topic} (All subtopics pending)")
        elif remaining_subtopics:
            pending_details.append(f"{topic}: {', '.join(remaining_subtopics)} remaining")
    
    # Adding the pending details to the chart
    plt.text(0, -1.2, "Pending Topics:", ha='center', fontsize=10, fontweight='bold')
    for i, detail in enumerate(pending_details):
        plt.text(0, -1.3 - (i * 0.1), detail, ha='center', fontsize=9)

    plt.show()

# Class for continuous speech recognition
class ContinuousSpeechRecognition:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.all_collected_text = []  # Store all collected speech

    def listen(self):
        with self.microphone as source:
            print("Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source)
            print("Listening... (Say 'stop the class' to stop)")

            while True:
                try:
                    audio = self.recognizer.listen(source, timeout=5)
                    text = self.recognizer.recognize_google(audio)
                    print(f"Recognized: {text}")

                    if "stop the class" in text.lower():
                        print("Ending class...")
                        break

                    # Collect the recognized text
                    self.all_collected_text.append(text)

                except sr.UnknownValueError:
                    print("Sorry, I did not understand that. Please try again.")
                except sr.RequestError as e:
                    print(f"Could not request results from Google Speech Recognition service; {e}")
                except Exception as e:
                    print(f"An error occurred: { e}")

    def generate_final_report(self):
        # Combine all collected text into a single string
        final_text = " ".join(self.all_collected_text)
        covered_subtopics = analyze_speech_for_curriculum_adherence(final_text)
        print(f"Final Covered Subtopics: {covered_subtopics}")
        generate_pie_chart(covered_subtopics)

if __name__ == "__main__":
    recognizer = ContinuousSpeechRecognition()
    recognizer.listen()
    recognizer.generate_final_report()