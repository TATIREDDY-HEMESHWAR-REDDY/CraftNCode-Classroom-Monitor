import re
import time

import matplotlib.pyplot as plt
import speech_recognition as sr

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
        except sr.WaitTimeoutError:
            return None  # nobody spoke within the timeout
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
attentive_keywords = ["i didn't understand", "i didn’t understand", "can you explain", "could you clarify", "what do you mean", "i have a question"]

ENGAGEMENT_THRESHOLD = 7   # seconds: a reply faster than this is HIGH engagement
RESPONSE_TIMEOUT = 30      # seconds to wait for any reply before marking it LOW


# Function to check if text contains any keyword from a list.
# Whole words/phrases only: "is" must not match "this".
def contains_keyword(text, keywords):
    text = text.lower()
    return any(re.search(r"\b" + re.escape(keyword) + r"\b", text) for keyword in keywords)


def classify_response(response_time, threshold=ENGAGEMENT_THRESHOLD):
    return "HIGH" if response_time < threshold else "LOW"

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
    attentive_times = []  # Interaction numbers where a student asked for clarification
    engagement_threshold = ENGAGEMENT_THRESHOLD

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

            # Wait for a student response (gives up after RESPONSE_TIMEOUT seconds)
            response_time = None
            while time.time() - question_time < RESPONSE_TIMEOUT:
                if recognize_speech_from_microphone():
                    response_time = time.time() - question_time
                    break
            if response_time is None:
                response_time = float(RESPONSE_TIMEOUT)
                print("No response.")
            times.append(response_time)  # Store time difference

            # Determine engagement level
            level = classify_response(response_time, engagement_threshold)
            engagement_data.append(level)
            print(f"Student engagement is {level}.")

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
                    attentive_times.append(len(times))  # Mark which interaction it happened in
                    clarification_received = True  # Exit the loop after a clarification is heard

            # After handling clarifications, return to waiting for the next teacher question
            print("Ready for the next question or 'class ended'.")
            continue  # This continues the main loop to wait for the next question from the teacher

    # Plotting the engagement data
    plot_engagement_graph(times, engagement_data, attentive_times, engagement_threshold)

# Plotting function to show engagement over time
def plot_engagement_graph(times, engagement_data, attentive_times, threshold, save_path="engagement_report.png", show=True):
    if not times:
        print("No interactions recorded, nothing to plot.")
        return None

    # Create the plot
    plt.figure(figsize=(10, 6))
    plt.plot(range(1, len(times) + 1), times, marker='o', color='b', label="Response Time (s)")

    # Add a threshold line at 7 seconds
    plt.axhline(y=threshold, color='r', linestyle='--', label="Engagement Threshold (7s)")

    # Plot the attentive moments with green dots (one legend entry)
    for n, interaction in enumerate(attentive_times):
        plt.scatter(interaction, times[interaction - 1], color='green', s=80, zorder=5,
                    label="Attentive (Clarifications)" if n == 0 else None)

    # Annotate each point with engagement status
    for i, (response_time, engagement) in enumerate(zip(times, engagement_data), start=1):
        plt.text(i, response_time, f"{engagement}", ha='center', va='bottom')

    # Set plot labels and title
    plt.title("Student Engagement and Attentiveness Over Class Interactions", fontsize=16)
    plt.xlabel("Interaction Count", fontsize=12)
    plt.ylabel("Response Time (seconds)", fontsize=12)
    plt.ylim(0, max(max(times), threshold) + 1)
    plt.legend()
    plt.grid(True)
    plt.savefig(save_path, bbox_inches="tight")
    if show:
        plt.show()
    plt.close()
    return save_path

if __name__ == "__main__":
    detect_engagement()