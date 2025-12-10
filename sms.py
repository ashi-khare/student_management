import os
import datetime
import random

stu =[]
current = None

student_file= 'student.txt'

q_subjects = ['PYTHON','DBMS','DSA']
q_file_prefix = 'quizzz_'
q_result = 'result.txt'
q_enroll = 'enrollment.txt'
q_per_sub = 5



def load_data_lines(filename):
    
    if not os.path.exists(filename) or os.path.getsize(filename)==0:
        return []
    with open(filename, 'r') as file:
        return file.readlines()

def save_data_lines(filename,data):
   
    with open(filename,'w') as file:
        file.writelines(data)



def load_students():
   
    global stu
    lines=load_data_lines(student_file)
    stu = []

    for line in lines:
        try:
           
            parts = line.strip().split('|')
            if len(parts)== 4:
                stu.append({
                    'student_id' : parts[0],
                    'password' : parts[1],
                    'first_nm' : parts[2],
                    'last_nm' : parts[3]
                })
        except:
            continue

def save_students():
   
    lines = []
    for student in stu:
        line = f"{student['student_id']}|{student['password']}|{student['first_nm']}|{student['last_nm']}\n"
        lines.append(line)
    save_data_lines(student_file, lines)

def load_quiz_file(subject):
    filename = f"{q_file_prefix}{subject}.txt"
    lines = load_data_lines(filename)
    questions = []

    for line in lines:
        try:
            parts = line.strip().split('|')
            if len(parts) == 4:
                questions.append({
                    "q_id": parts[0],
                    "text": parts[1],
                    "options": parts[2].split('~'),  
                    "answer": parts[3]
                })
        except:
            continue
   
    return questions

def load_results_text():
    results = []
    lines = load_data_lines(q_result)
    for line in lines:
        try:
            parts = line.strip().split('|')
            if len(parts) == 5:
                results.append({
                    "student_id": parts[0],
                    "subject": parts[1],
                    "score": int(parts[2]),
                    "total": int(parts[3]),
                    "timestamp": parts[4]
                })
        except:
            continue
    return results

def save_results_text(results):
    lines = []
    for result in results:
        line = f"{result['student_id']}|{result['subject']}|{result['score']}|{result['total']}|{result['timestamp']}\n"
        lines.append(line)
    save_data_lines(q_result, lines)



def take_quiz_flow():
    global current
    if not current:
        print("\nERROR: You must be logged in to take a quiz.")
        return

    print("\nAvailable Quizzes")

    available_subjects = []
    for i, subject in enumerate(q_subjects):
        questions = load_quiz_file(subject)
        if len(questions) >= q_per_sub:
            print(f"  {i+1}. {subject} ")
            available_subjects.append(subject) 
        else:
             print(f"  {i+1}. {subject} unavailable")
             
    if not available_subjects:
        print("\nNo quizzes available yet that meet the minimum question requirement.")
        return
    
    try:
        choice = int(input("\nEnter the number of the quiz subject you want to take: "))
        if 1 <= choice <= len(q_subjects):
            subject_to_take = q_subjects[choice - 1]
            if subject_to_take in available_subjects:
                take_quiz(subject_to_take, current['student_id'])
            else:
                print("Quiz not available or has no questions.")
        else:
            print("Invalid choice.")
    except ValueError:
        print("\nInvalid input. Please enter a number.")

def take_quiz(subject, student_id):
   
    questions = load_quiz_file(subject)

    if len(questions) < q_per_sub:
        print(f"Error: Quiz for {subject} does not have enough questions (need {q_per_sub}).")
        return

    
    selected_questions = random.sample(questions, k=q_per_sub)

    print(f"\n Starting Quiz: {subject} ")
    score = 0
    total_questions = q_per_sub
    
    
    for i, q in enumerate(selected_questions):
        print(f"Q{i+1}: {q['text']}")

        
        for j, option in enumerate(q['options']):
            print(f"  {j+1}. {option}")

        while True:
            try:
                user_num = int(input(f"Your answer (enter option number 1-{len(q['options'])}): ").strip())
                if 1 <= user_num <= len(q['options']):
                    chosen_answer = q['options'][user_num - 1]
                    break
                else:
                    print(f"Invalid option number. Please enter a number between 1 and {len(q['options'])}.")
            except ValueError:
                print("Invalid input. Please enter a number.")

               
        
        if chosen_answer == q['answer']:
            print("Correct!")
            score += 1
        else:
            print(f"Incorrect. The correct answer was: {q['answer']}")

    print("\n" + "=" * 20)
    print("\nQuiz Finished")
    print(f"Your final score: {score} out of {total_questions} ")
    
    results = load_results_text()
    new_result = {
        "student_id": student_id,
        "subject": subject,
        "score": score,
        "total": total_questions,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    results.append(new_result)
    save_results_text(results)
    print(f"Your result has been logged for {subject}.")
    

def view_results(student_id=None):
    results = load_results_text()
    
    if not results:
        print("\nNo quiz results have been recorded yet.")
        return
        
    if student_id:
        results = [r for r in results if r['student_id'] == student_id]
        if not results:
            print(f"\nNo quiz results found for your ID: {student_id}.")
            return
            
    print("\n--- Student Quiz Results History ---")

    for result in results:
        
        if not student_id:
            print(f"Student ID: {result['student_id']}")
            
        print(f"Quiz Subject: {result['subject']}")
        print(f"Score: {result['score']}/{result['total']}")
        print(f"Date: {result['timestamp']}")

def quiz_menu():
    global current
    if not current:
        print("\nPlease login to access the Quiz Section!")
        return

    while True:
        print("\n==== Quiz Section ===")
        print(f"Welcome, {current['first_nm']} {current['last_nm']}!")
        
        print("1. Take a Quiz")
        print("2. View My Results History")
        print("3. Back to Main Menu")
            
        choice = input("\nEnter your choice (1/2/3): ").strip() 
        if choice == '1':
            take_quiz_flow()
        elif choice == '2':
            view_results(current['student_id'])
        elif choice == '3':
            break 
        else:
            print("\nInvalid choice selected!!")
            

def find_stu(student_id):
    for student in stu:
        if student['student_id'] == student_id:
            return student
    return None

def register():
    print("\n1. Registration")

    student_id = input("\nEnter your Student Id:").strip().upper()
    if find_stu(student_id):
        print("\nERROR : Registration already exists!!!, TRY AGAIN")
        return

    password = input("Create a password:").strip()

    first_nm = input("\nEnter your first name:").strip()
    last_nm = input("Enter your last name:").strip()

    new_stu = {'student_id':student_id, 'password':password, 'first_nm':first_nm, 'last_nm':last_nm}
    stu.append(new_stu)
    save_students() 
    print(f"\nWelcome {student_id}, you have been successfully registered.")

def login():
    global current
    if current:
        print(f"\n{current['student_id']} you are already logged in!!")
        return

    print("\n2. Login")

    student_id = input("\nEnter your student id:").strip().upper()
    password = input("\nEnter your password:").strip()

    student = find_stu(student_id)

    if student and student['password'] == password:
        current = student
        print(f"\nWelcome to LNCT {current['first_nm']} {current['last_nm']}")
    else:
        print("\nInvalid credentials!!!")

def show_profile():
    global current
    if not current:
        print("\nPlease login to see your profile!!")
        return

    print("\n3. Profile")
    print(f"\nSTUDENT ID: {current['student_id']}")
    print(f"\nFIRST NAME: {current['first_nm']}")
    print(f"\nLAST NAME: {current['last_nm']}")

def update_profile():
    global current
    if not current:
        print("\n You need to login to update!!")
        return
    print("\n4. Update Profile")
    print(f"\nCurrent name {current['first_nm']} {current['last_nm']}")

    new_first = input ("\nEnter new first name or press enter to pass:").strip()
    new_last = input ("\nEnter new last name or press enter to pass:").strip()

    if new_first:
        current['first_nm']= new_first

    if new_last:
        current['last_nm']=new_last

    save_students() 
    print("\nSUCCESS!! profile has been updated")
    show_profile()

def load_enrollment():
    lines = load_data_lines(q_enroll)
    enrollments = []
    for line in lines:
        try:
            parts = line.strip().split('|')
            if len(parts) == 2:
                enrollments.append({
                    'student_id': parts[0],
                    'subject': parts[1]
                })
        except:
            continue
    return enrollments

def save_enrollment(enrollments):
    lines = []
    for e in enrollments:
        line = f"{e['student_id']}|{e['subject']}\n"
        lines.append(line)
    save_data_lines(q_enroll, lines)


def enroll_course():
    global current
    if not current:
        print("\nERROR: You must be logged in to manage course enrollment.")
        return

    student_id = current['student_id']
    all_enrollments = load_enrollment()
    
    
    my_enrollments = [e['subject'] for e in all_enrollments if e['student_id'] == student_id]
    
    print("\n--- Course Enrollment ---")
    print(f"Your currently enrolled courses: {', '.join(my_enrollments) if my_enrollments else 'None'}")
    print("\nAvailable Subjects to Enroll:")
    
    available_to_enroll = [s for s in q_subjects if s not in my_enrollments]
    
    if not available_to_enroll:
        print("\nYou are currently enrolled in all available subjects.")
        return

    for i, subject in enumerate(available_to_enroll):
        print(f" {i+1}. {subject}")

    try:
        choice = input(f"\nEnter the number of the course to enroll in (1-{len(available_to_enroll)}): ")
        choice_index = int(choice) - 1
        
        if 0 <= choice_index < len(available_to_enroll):
            subject_to_enroll = available_to_enroll[choice_index]
            
           
            new_enrollment = {'student_id': student_id, 'subject': subject_to_enroll}
            all_enrollments.append(new_enrollment)
            save_enrollment(all_enrollments)
            
            print(f"\nSUCCESS: You have successfully enrolled in {subject_to_enroll}.")
        else:
            print("Invalid choice.")
    except ValueError:
        print("Invalid input. Please enter a number.")

def logout():
    global current
    if not current:
        print("\n You are not logged in")
        return

    current = None
    print("\nThank you for using LNCT PORTAL. Have a good day ahead!")

def menu():
    global current
    while True:
        print("\n-------------------------")
        print("STUDENT PROFILE SYSTEM")
        print("-------------------------")
        print(f"\nWelcome to LNCT LOGIN PORTAL.")
        print("\n1. Register")
        print("2. Login")
        print("3. Show profile")
        print("4. Update profile")
        print("5. Logout")
        print("6. Quiz")
        print("7. Course Management")
        print("8. Exit")

        choice = input("\n Enter your choice (1/2/3/4/5/6/7/8):")
        if choice == '1':
            register()
        elif choice == '2':
            login()
        elif choice == '3':
            show_profile()
        elif choice == '4':
            update_profile()
        elif choice == '5':
            logout()
        elif choice == '6':
            quiz_menu()
        elif choice == '7':
            enroll_course()
        elif choice == '8':
            terminate()
            break
        else:
            print("\nInvalid choice selected!! Please choose the correct choice:")

        
def terminate():
    print("\nTerminating portal. Have a good day.")

if __name__=="__main__":
    load_students()
    menu()
