"""
Personal Study & Exam Revision Planner

Description:

An interactive CLI application for logging courses or exam topics,
scheduling study sessions, tracking study hours against targets,
and providing priority alerts for topics with low progress.
"""

from datetime import datetime

# Tuple for priority progress percentage thresholds:
# (critical_limit, attention_limit, completion_limit)
PRIORITY_THRESHOLDS = (0.40, 0.75, 1.00)


# =====================================================================
# CLASSES (OOP)
# =====================================================================

class Topic:
    """Represents a topic or course that needs to be studied."""

    def __init__(self, topic_id: str, name: str, difficulty: str, target_hours: float):
        """Initializes a Topic object with its basic attributes."""
        self.topic_id = topic_id.upper()
        self.name = name
        self.difficulty = difficulty.capitalize()
        self.target_hours = target_hours
        self.logged_hours = 0.0

    def add_hours(self, hours: float) -> None:
        """Adds study duration to the total logged study hours."""
        if hours > 0:
            self.logged_hours += hours

    def get_remaining_hours(self) -> float:
        """Calculates the remaining study hours needed to reach the target."""
        remaining = self.target_hours - self.logged_hours
        return max(0.0, remaining)


class StudySession:
    """Represents a completed or scheduled study session."""

    def __init__(self, topic: Topic, duration: float, date_str: str):
        """Initializes a StudySession object linked to a Topic object."""
        self.topic = topic
        self.duration = duration
        self.date_str = date_str

    def format_row(self) -> str:
        """Returns a neatly formatted string representing one session table row."""
        return (
            f"{self.date_str:<12} | {self.topic.topic_id:<8} | "
            f"{self.topic.name:<22} | {self.duration:>6.1f} hrs"
        )

    def get_summary(self) -> str:
        """Returns a short summary of the study session."""
        return f"[{self.date_str}] {self.topic.name} ({self.duration:.1f} hrs)"


class StudyPlanner:
    """Manages a collection of topics (dict) and study session logs (list)."""

    def __init__(self, thresholds: tuple[float, float, float]):
        """Initializes StudyPlanner with empty collections and priority thresholds."""
        self.topics: dict[str, Topic] = {}        # Dict: topic_id -> Topic object
        self.sessions: list[StudySession] = []    # List: collection of StudySession objects
        self.thresholds = thresholds              # Tuple: priority thresholds

    def add_topic(self, topic: Topic) -> bool:
        """Adds a new topic if its ID does not already exist. Returns True if successful."""
        if topic.topic_id in self.topics:
            return False
        self.topics[topic.topic_id] = topic
        return True

    def log_session(self, topic_id: str, duration: float, date_str: str) -> bool:
        """Records a new study session and updates the logged hours of its associated topic."""
        topic_id = topic_id.upper()
        if topic_id not in self.topics:
            return False
        topic = self.topics[topic_id]
        session = StudySession(topic, duration, date_str)
        self.sessions.append(session)
        topic.add_hours(duration)
        return True

    def get_total_hours(self) -> tuple[float, float]:
        """Calculates the total logged study hours and total target hours of all topics."""
        total_logged = 0.0
        total_target = 0.0
        for topic in self.topics.values():
            total_logged += topic.logged_hours
            total_target += topic.target_hours
        return total_logged, total_target

    def get_neglected_topics(self) -> list[Topic]:
        """Returns a list of topics with progress below the attention threshold."""
        neglected = []
        warning_limit = self.thresholds[1]
        for topic in self.topics.values():
            progress = calculate_progress(topic.logged_hours, topic.target_hours)
            if progress < warning_limit:
                neglected.append(topic)
        return neglected


# =====================================================================
# HELPER FUNCTIONS (Reusable, with parameters and return values)
# =====================================================================

def calculate_progress(logged: float, target: float) -> float:
    """Calculates the progress ratio (0.0 to 1.0+) based on logged hours and target hours."""
    if target <= 0:
        return 0.0
    return logged / target


def evaluate_priority(progress: float, thresholds: tuple[float, float, float]) -> str:
    """
    Determines the topic priority status based on its progress ratio and threshold tuple.
    Uses if/elif/else statements to classify priority warnings.
    """
    low_limit, mid_limit, done_limit = thresholds
    if progress >= done_limit:
        return "COMPLETED (Target Achieved)"
    elif progress >= mid_limit:
        return "ON TRACK (Good Progress)"
    elif progress >= low_limit:
        return "MEDIUM (Needs Improvement)"
    else:
        return "HIGH ALERT (Neglected!)"


def get_non_empty_input(prompt: str) -> str:
    """Requests text input from the user and ensures that it is not empty."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("  [Error] Input cannot be empty. Please try again.")


def get_positive_float(prompt: str) -> float:
    """Requests a positive decimal number with try/except error handling."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value > 0:
                return value
            print("  [Error] The value must be greater than 0.")
        except ValueError:
            print("  [Error] Please enter a valid number (e.g., 2 or 1.5).")


def get_valid_date(prompt: str) -> str:
    """Validates date input using the YYYY-MM-DD format."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            # If left empty, use today's date for convenience
            return datetime.now().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("  [Error] Invalid date format. Use YYYY-MM-DD (e.g., 2026-12-20).")


# =====================================================================
# DISPLAY / REPORT FUNCTIONS
# =====================================================================

def print_topics_table(planner: StudyPlanner) -> None:
    """Displays all topics along with their progress and priority status in a table."""
    if not planner.topics:
        print("\n  No topics have been registered yet. Please add a topic first.")
        return

    print("\n" + "=" * 92)
    print(
        f"{'ID':<8} | {'Topic Name':<22} | {'Difficulty':<10} | "
        f"{'Hours':>11} | {'Progress':>7} | {'Priority Status'}"
    )
    print("-" * 92)

    for topic in planner.topics.values():
        progress = calculate_progress(topic.logged_hours, topic.target_hours)
        status = evaluate_priority(progress, planner.thresholds)
        hours_str = f"{topic.logged_hours:.1f}/{topic.target_hours:.1f}"
        print(
            f"{topic.topic_id:<8} | {topic.name:<22} | {topic.difficulty:<10} | "
            f"{hours_str:>11} | {progress * 100:>6.1f}% | {status}"
        )

    print("=" * 92)


def print_sessions_report(planner: StudyPlanner) -> None:
    """Displays the study session history in a neatly formatted table."""
    if not planner.sessions:
        print("\n  No study sessions have been recorded yet.")
        return

    print("\n" + "=" * 58)
    print(f"{'Date':<12} | {'ID':<8} | {'Topic Name':<22} | {'Duration':>10}")
    print("-" * 58)

    for session in planner.sessions:
        print(session.format_row())

    print("=" * 58)


def print_priority_warnings(planner: StudyPlanner) -> None:
    """Displays a summary of total study hours and warnings for neglected topics."""
    total_logged, total_target = planner.get_total_hours()
    overall_progress = calculate_progress(total_logged, total_target)

    print("\n" + "=" * 60)
    print("PROGRESS SUMMARY & PRIORITY WARNINGS")
    print("-" * 60)
    print(f"Total Registered Topics : {len(planner.topics)}")
    print(f"Total Study Sessions    : {len(planner.sessions)}")
    print(f"Total Logged Hours      : {total_logged:.1f} / {total_target:.1f} hrs ({overall_progress * 100:.1f}%)")
    print("-" * 60)

    neglected = planner.get_neglected_topics()
    if not planner.topics:
        print("No topic data is available for analysis.")
    elif not neglected:
        print("Great job! All topics are on track or completed.")
    else:
        print("Topics that require immediate attention:")
        for topic in neglected:
            progress = calculate_progress(topic.logged_hours, topic.target_hours)
            status = evaluate_priority(progress, planner.thresholds)
            print(
                f"  - [{topic.topic_id}] {topic.name} "
                f"({topic.get_remaining_hours():.1f} hrs remaining) -> {status}"
            )
    print("=" * 60)


def seed_sample_data(planner: StudyPlanner) -> None:
    """Adds sample data so the program can be demonstrated immediately."""
    sample_topics = [
        Topic("CT101", "Computational Thinking", "Medium", 10.0),
        Topic("MA102", "Calculus I", "Hard", 12.0),
        Topic("PH103", "Physics Basics", "Hard", 8.0),
    ]
    for topic in sample_topics:
        planner.add_topic(topic)

    planner.log_session("CT101", 8.0, "2026-12-10")
    planner.log_session("MA102", 5.5, "2026-12-12")
    planner.log_session("PH103", 1.5, "2026-12-15")


def show_menu() -> None:
    """Displays the application's main menu."""
    print("\n--- PERSONAL STUDY & EXAM REVISION PLANNER ---")
    print("1. View All Topics & Progress")
    print("2. Add a New Topic")
    print("3. Log a Study Session")
    print("4. View Study Session History")
    print("5. View Progress Summary & Priority Warnings")
    print("0. Exit")


# =====================================================================
# MAIN LOOP
# =====================================================================

def main() -> None:
    """Main function that runs the application's menu loop."""
    planner = StudyPlanner(PRIORITY_THRESHOLDS)
    seed_sample_data(planner)

    print("Welcome to the Personal Study & Exam Revision Planner!")
    print("(Sample data has been loaded so you can try the application immediately.)")

    running = True
    while running:
        show_menu()
        choice = input("Select a menu option (0-5): ").strip()

        # Uses match/case as required by Python 3.10+
        match choice:
            case "1":
                print_topics_table(planner)

            case "2":
                print("\n[Add a New Topic]")
                topic_id = get_non_empty_input("Topic Code/ID (e.g., CS201): ").upper()
                if topic_id in planner.topics:
                    print(f"  [Error] A topic with ID '{topic_id}' already exists.")
                    continue
                name = get_non_empty_input("Topic Name: ")
                difficulty = get_non_empty_input("Difficulty Level (Easy/Medium/Hard): ").capitalize()
                if difficulty not in ("Easy", "Medium", "Hard"):
                    print("  [Info] Unrecognized difficulty. Automatically set to 'Medium'.")
                    difficulty = "Medium"
                target_hours = get_positive_float("Target Study Hours: ")

                new_topic = Topic(topic_id, name, difficulty, target_hours)
                planner.add_topic(new_topic)
                print(f"  [Success] Topic '{name}' ({topic_id}) has been added successfully!")

            case "3":
                if not planner.topics:
                    print("\n  [Error] No topics available. Please add a topic first.")
                    continue
                print("\n[Log a Study Session]")
                print_topics_table(planner)
                topic_id = get_non_empty_input("Enter the ID of the topic studied: ").upper()
                if topic_id not in planner.topics:
                    print(f"  [Error] Topic ID '{topic_id}' was not found.")
                    continue
                duration = get_positive_float("Study Duration (hours): ")
                date_str = get_valid_date("Date (YYYY-MM-DD, leave empty for today): ")

                planner.log_session(topic_id, duration, date_str)
                print(f"  [Success] A {duration:.1f}-hour study session for '{topic_id}' has been recorded!")

            case "4":
                print_sessions_report(planner)

            case "5":
                print_priority_warnings(planner)

            case "0":
                print("\nThank you for using the Study Planner. Good luck with your exams!")
                running = False

            case _:
                print("  [Error] Invalid choice. Please enter a number from 0 to 5.")


if __name__ == "__main__":
    main()
