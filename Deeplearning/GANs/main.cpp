#include <iostream>
#include <string>
using namespace std;

struct Student {
    int regNo;
    string name;
    string course;
    string hallID;
    int row;
    int col;

    Student(int r, string n, string c) {
        regNo = r;
        name = n;
        course = c;
        hallID = "Unassigned";
        row = -1;
        col = -1;
    }

    string getDetails() {
        if (row == -1) {
            return "[" + to_string(regNo) + "] " + name +
                   " (" + course + ") -> Unassigned";
        }
        return "[" + to_string(regNo) + "] " + name +
               " (" + course + ") -> Hall " + hallID +
               ", Seat (" + to_string(row + 1) +
               "," + to_string(col + 1) + ")";
    }
};

struct QueueNode {
    Student* data;
    QueueNode* next;

    QueueNode(Student* s) {
        data = s;
        next = NULL;
    }
};

struct StudentQueue {
    QueueNode* front;
    QueueNode* rear;
    StudentQueue() {
        front = NULL;
        rear = NULL;
    }
    bool isEmpty() {
        return front == NULL;
    }

    void enqueue(Student* s) {
        QueueNode* newNode = new QueueNode(s);
        if (isEmpty()) {
            front = rear = newNode;
        }
        else {
            rear->next = newNode;
            rear = newNode;
        }
    }

    Student* dequeue() {
        if (isEmpty())
            return NULL;

        QueueNode* temp = front;
        Student* s = front->data;
        front = front->next;

        if (front == NULL) {
            rear = NULL;
        }

        delete temp;
        return s;
    }
    bool contains(int regNo) {
        QueueNode* curr = front;
        while (curr != NULL) {
            if (curr->data->regNo == regNo)
                return true;
            curr = curr->next;
        }
        return false;
    }
};

struct ExamHall {
    string hallID;
    int rows;
    int cols;

    Student*** seats; 
    ExamHall* next;    

    ExamHall(string id, int r, int c) {
        hallID = id;
        rows = r;
        cols = c;
        next = NULL;
        seats = new Student**[rows];
        for (int i = 0; i < rows; i++) {
            seats[i] = new Student*[cols];
            for (int j = 0; j < cols; j++) {
                seats[i][j] = NULL;
            }
        }
    }

    void displaySeating() {
        cout << "\nSeating Arrangement: Hall " << hallID
             << " (Capacity: " << rows * cols << ") ---\n";
        for (int i = 0; i < rows; i++) {
            cout << "Row " << i + 1 << ": ";
            for (int j = 0; j < cols; j++) {
                if (seats[i][j] != NULL) {
                    cout << "[ " << seats[i][j]->regNo << " ] ";
                }
                else {
                    cout << "[ EMPTY ] ";
                }
            }
            cout << "\n";
        }
    }
};

struct BSTNode {
    Student* student;
    BSTNode* left;
    BSTNode* right;

    BSTNode(Student* s) {
        student = s;
        left = NULL;
        right = NULL;
    }
};

struct StudentBST {
    BSTNode* root;
    StudentBST() {
        root = NULL;
    }

    BSTNode* insertRec(BSTNode* node, Student* s) {
        if (node == NULL) {
            return new BSTNode(s);
        }
        if (s->regNo < node->student->regNo) {
            node->left = insertRec(node->left, s);
        }
        else if (s->regNo > node->student->regNo) {
            node->right = insertRec(node->right, s);
        }
        return node;
    }
    void insert(Student* s) {
        root = insertRec(root, s);
    }
    Student* searchRec(BSTNode* node, int regNo) {
        if (node == NULL)
            return NULL;
        if (node->student->regNo == regNo)
            return node->student;
        if (regNo < node->student->regNo) {
            return searchRec(node->left, regNo);
        }
        return searchRec(node->right, regNo);
    }
    Student* search(int regNo) {
        return searchRec(root, regNo);
    }
};

struct RecordNode {
    string recordText;
    RecordNode* next;
    RecordNode(string text) {
        recordText = text;
        next = NULL;
    }
};

struct ExamRecordList {
    RecordNode* head;
    ExamRecordList() {
        head = NULL;
    }
    void addRecord(string text) {
        RecordNode* newNode = new RecordNode(text);

        if (head == NULL) {
            head = newNode;
            return;
        }
        RecordNode* curr = head;
        while (curr->next != NULL) {
            curr = curr->next;
        }
        curr->next = newNode;
    }
    void displayRecords() {
        cout << "\n Examination Allocation Log (Linked List)\n";
        if (head == NULL) {
            cout << "No examination records available.\n";
            return;
        }
        RecordNode* curr = head;
        while (curr != NULL) {
            cout << " -> " << curr->recordText << "\n";
            curr = curr->next;
        }
    }
};

struct ExamSeatingSystem {
    StudentQueue waitingQueue;
    ExamHall* hallHead;
    StudentBST directory;
    ExamRecordList examRecords;

    ExamSeatingSystem() {
        hallHead = NULL;
    }
    void addHall(string hallID, int rows, int cols) {
        ExamHall* newHall = new ExamHall(hallID, rows, cols);
        if (hallHead == NULL) {
            hallHead = newHall;
        }
        else {
            ExamHall* curr = hallHead;
            while (curr->next != NULL) {
                curr = curr->next;
            }
            curr->next = newHall;
        }
        cout << "Hall " << hallID << " added ("
             << rows << "x" << cols << " = "
             << rows * cols << " seats).\n";
    }
    void registerStudent(int regNo, string name, string course) {
        if (directory.search(regNo) != NULL ||
            waitingQueue.contains(regNo)) {
            cout << "Error: Student with Reg No " << regNo << " is already registered!\n";
            return;
        }
        Student* s = new Student(regNo, name, course);
        waitingQueue.enqueue(s);
        cout << "Registered: " << name << " (" << regNo << ") added to queue.\n";
    }
    void allocateSeats() {
        cout << "\nStarting automatic seat allocation...\n";
        int allocatedCount = 0;
        ExamHall* currHall = hallHead;
        while (currHall != NULL && !waitingQueue.isEmpty()) {
            for (int r = 0; r < currHall->rows; r++) {
                for (int c = 0; c < currHall->cols; c++) {
                    if (waitingQueue.isEmpty())
                        break;
                    if (currHall->seats[r][c] == NULL) {
                        Student* s = waitingQueue.dequeue();
                        s->hallID = currHall->hallID;
                        s->row = r;
                        s->col = c;
                        currHall->seats[r][c] = s;
                        directory.insert(s);
                        examRecords.addRecord(s->getDetails());
                        allocatedCount++;
                    }
                }
            }
            currHall = currHall->next;
        }
        cout << "Allocation complete. " << allocatedCount << " student(s) seated.\n";
        if (!waitingQueue.isEmpty()) {
            cout << "Warning: Insufficient hall capacity! " << "Some students remain in the queue.\n";
        }
    }

    void searchStudent(int regNo) {
        Student* s = directory.search(regNo);
        if (s != NULL) {
            cout << "\nSearch Found: "<< s->getDetails() << "\n";
        }
        else if (waitingQueue.contains(regNo)) {
            cout << "\nSearch Found: Student "<< regNo << " is registered and waiting in queue.\n";
        }
        else {
            cout << "\nSearch Result: Student "<< regNo << " not found.\n";
        }
    }
    void displayAllHalls() {
        ExamHall* curr = hallHead;
        if (curr == NULL) {
            cout << "\nNo halls configured.\n";
            return;
        }
        while (curr != NULL) {
            curr->displaySeating();
            curr = curr->next;
        }
    }
};

int main() {
    ExamSeatingSystem system;
    int choice;
    while (true) {
        cout << "1. Add Examination Hall\n";
        cout << "2. Register Student\n";
        cout << "3. Automatically Allocate Seats\n";
        cout << "4. Search Student by Registration Number\n";
        cout << "5. Display Hall Seating Arrangements\n";
        cout << "6. View Examination Records (Linked List)\n";
        cout << "7. Exit\n";
        cout << "Enter choice: ";
        cin >> choice;
        if (choice == 1) {
            string id;
            int r, c;
            cout << "Enter Hall ID: ";
            cin >> id;
            cout << "Enter Rows and Columns: ";
            cin >> r >> c;
            system.addHall(id, r, c);
        }
        else if (choice == 2) {
            int reg;
            string name, course;
            cout << "Enter Registration Number: ";
            cin >> reg;
            cin.ignore();
            cout << "Enter Student Name: ";
            getline(cin, name);
            cout << "Enter Course Code: ";
            cin >> course;
            system.registerStudent(reg, name, course);
        }
        else if (choice == 3) {
            system.allocateSeats();
        }
        else if (choice == 4) {
            int reg;
            cout << "Enter Registration Number to search: ";
            cin >> reg;
            system.searchStudent(reg);
        }
        else if (choice == 5) {
            system.displayAllHalls();
        }
        else if (choice == 6) {
            system.examRecords.displayRecords();
        }
        else if (choice == 7) {
            cout << "Exiting system :)\n";
            break;
        }
        else {
            cout << "Invalid choice. Try again :(\n";
        }
    }
    return 0;
}
