import speech_recognition as sr
import time
import matplotlib.pyplot as plt

# Initialize recognizer
recognizer = sr.Recognizer()

# Function to recognize speech and return text
def recognize_speech_from_microphone():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=5)
            return recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            print("Could not understand audio.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None
        except Exception as e:
            print(f"An error occurred: {e}")
            return None

# Keywords to identify teacher questions, control commands, and attentive phrases
question_keywords = ["what", "how", "can", "is", "do", "answer", "the question is"]
start_keywords = ["class started"]
end_interaction_keywords = ["ok ended"]
end_class_keywords = ["class ended"]
attentive_keywords = ["i didn’t understand", "can you explain", "could you clarify", "what do you mean", "i have a question"]

# Function to check if text contains any keyword from a list
def contains_keyword(text, keywords):
    return any(keyword in text.lower() for keyword in keywords)

# Main function to run the engagement detection program
def detect_engagement():
    print("Waiting for the teacher to start the class...")

    # Wait for "class started" command
    while True:
        recognized_text = recognize_speech_from_microphone()
        if recognized_text and contains_keyword(recognized_text, start_keywords):
            print("Class started.")
            break

    engagement_data = []
    times = []
    attentive_times = []  # List to track times when students ask for clarification
    engagement_threshold = 7  # seconds

    # Loop to track interactions
    while True:
        print("Listening for a question or 'class ended' command...")
        recognized_text = recognize_speech_from_microphone()

        # If teacher says "class ended," terminate the program
        if recognized_text and contains_keyword(recognized_text, end_class_keywords):
            print("Class ended. Exiting program...")
            break
        
        # Detect teacher's question
        if recognized_text and contains_keyword(recognized_text, question_keywords):
            print("Teacher asked a question.")
            question_time = time.time()

            # Wait for a student response
            while True:
                response_text = recognize_speech_from_microphone()
                if response_text:
                    response_time = time.time() - question_time
                    times.append(response_time)  # Store time difference

                    # Determine engagement level
                    if response_time < engagement_threshold:
                        engagement_data.append("HIGH")
                        print("Student engagement is HIGH.")
                    else:
                        engagement_data.append("LOW")
                        print("Student engagement is LOW.")
                    break

            # Wait for "ok ended" to reset and listen for the next question or end the interaction
            while True:
                print("Waiting for 'ok ended' to conclude this interaction...")
                end_text = recognize_speech_from_microphone()
                if end_text and contains_keyword(end_text, end_interaction_keywords):
                    print("Interaction ended by teacher.")
                    break

            # Now listen for student clarification phrases (like "I didn’t understand")
            print("Listening for student clarification or questions...")
            start_time = time.time()
            clarification_received = False  # Flag to track if a clarification was heard
            while not clarification_received and time.time() - start_time < 10:  # Timeout after 10 seconds
                clarification_text = recognize_speech_from_microphone()
                if clarification_text and contains_keyword(clarification_text, attentive_keywords):
                    print("Student is attentive.")
                    attentive_times.append(time.time())  # Mark the time when student asks for clarification
                    clarification_received = True  # Exit the loop after a clarification is heard

            # After handling clarifications, return to waiting for the next teacher question
            print("Ready for the next question or 'class ended'.")
            continue  # This continues the main loop to wait for the next question from the teacher

    # Plotting the engagement data
    plot_engagement_graph(times, engagement_data, attentive_times, engagement_threshold)

# Plotting function to show engagement over time
def plot_engagement_graph(times, engagement_data, attentive_times, threshold):
    # Convert engagement data to numerical values for plotting
    engagement_numeric = [1 if level == "HIGH" else 0 for level in engagement_data]

    # Create the plot
    plt.figure(figsize=(10, 6))
    plt.plot(range(1, len(times) + 1), times, marker='o', color='b', label="Response Time (s)")

    # Add a threshold line at 7 seconds
    plt.axhline(y=threshold, color='r', linestyle='--', label="Engagement Threshold (7s)")

    # Plot the attentive moments with green dots
    if attentive_times:
        # Match attentive times with the response times
        for attentive_time in attentive_times:
            closest_time_index = min(range(len(times)), key=lambda i: abs(times[i] - attentive_time))
            plt.scatter(closest_time_index + 1, times[closest_time_index], color='green', zorder=5, label="Attentive (Clarifications)")

    # Annotate each point with engagement status
    for i, (response_time, engagement) in enumerate(zip(times, engagement_data), start=1):
        plt.text(i, response_time, f"{engagement}", ha='center', va='bottom')

    # Set plot labels and title
    plt.title("Student Engagement and Attentiveness Over Class Interactions", fontsize=16)
    plt.xlabel("Interaction Count", fontsize=12)
    plt.ylabel("Response Time (seconds)", fontsize=12)
    plt.ylim(0, max(times) + 1)
    plt.legend()
    plt.grid(True)
    plt.show()

if __name__ == "__main__":
    detect_engagement()