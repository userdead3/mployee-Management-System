// ems_engine.cpp
// Employee Management System - Backend Engine
//
// This keeps the SAME singly linked-list logic as the original
// EmployeeManagementSystem.cpp (add / display / search / delete),
// but instead of printing menus and reading input interactively,
// it reads one command per line from stdin and writes a structured
// response to stdout. This lets any front-end (here, a Python GUI)
// drive the exact same C++ backend logic.
//
// PROTOCOL (one command per line, fields separated by '|'):
//
//   ADD|id|name|department|salary
//   LIST
//   SEARCH|id
//   DELETE|id
//   EXIT
//
// RESPONSES (always end with a line that is exactly "END"):
//
//   ADD    -> "OK|<message>"      or "ERROR|<message>"      then END
//   LIST   -> zero or more "EMP|id|name|department|salary"  then END
//   SEARCH -> "FOUND|id|name|department|salary" or "NOTFOUND" then END
//   DELETE -> "OK|<message>"      or "ERROR|<message>"      then END
//   EXIT   -> "BYE" then END (process then terminates)

#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include <cstdlib>
using namespace std;

struct Node
{
    int id;
    string name;
    string department;
    float salary;
    Node* next;
};

Node* head = NULL;

// ---- split a line into fields by '|' -----------------------------------
vector<string> splitFields(const string& line)
{
    vector<string> fields;
    stringstream ss(line);
    string field;
    while (getline(ss, field, '|'))
        fields.push_back(field);
    return fields;
}

// ---- original linked-list operations (unchanged core logic) -----------

bool employeeExists(int id)
{
    Node* ptr = head;
    while (ptr != NULL)
    {
        if (ptr->id == id) return true;
        ptr = ptr->next;
    }
    return false;
}

void addEmployee(int id, const string& name, const string& department, float salary)
{
    if (employeeExists(id))
    {
        cout << "ERROR|Employee ID " << id << " already exists" << endl;
        cout << "END" << endl;
        return;
    }

    Node* temp = new Node;
    temp->id = id;
    temp->name = name;
    temp->department = department;
    temp->salary = salary;
    temp->next = NULL;

    if (head == NULL)
    {
        head = temp;
    }
    else
    {
        Node* ptr = head;
        while (ptr->next != NULL)
            ptr = ptr->next;
        ptr->next = temp;
    }

    cout << "OK|Employee Added Successfully" << endl;
    cout << "END" << endl;
}

void displayEmployees()
{
    Node* ptr = head;
    while (ptr != NULL)
    {
        cout << "EMP|" << ptr->id << "|" << ptr->name << "|"
             << ptr->department << "|" << ptr->salary << endl;
        ptr = ptr->next;
    }
    cout << "END" << endl;
}

void searchEmployee(int id)
{
    Node* ptr = head;
    while (ptr != NULL)
    {
        if (ptr->id == id)
        {
            cout << "FOUND|" << ptr->id << "|" << ptr->name << "|"
                 << ptr->department << "|" << ptr->salary << endl;
            cout << "END" << endl;
            return;
        }
        ptr = ptr->next;
    }
    cout << "NOTFOUND" << endl;
    cout << "END" << endl;
}

void deleteEmployee(int id)
{
    Node* current = head;
    Node* previous = NULL;

    while (current != NULL && current->id != id)
    {
        previous = current;
        current = current->next;
    }

    if (current == NULL)
    {
        cout << "ERROR|Employee Not Found" << endl;
        cout << "END" << endl;
        return;
    }

    if (previous == NULL)
        head = current->next;
    else
        previous->next = current->next;

    delete current;

    cout << "OK|Employee Deleted Successfully" << endl;
    cout << "END" << endl;
}

// ---- command loop --------------------------------------------------------

int main()
{
    // Make sure output is flushed immediately after every command,
    // since the Python GUI reads this line by line in real time.
    ios::sync_with_stdio(false);

    string line;
    while (getline(cin, line))
    {
        if (line.empty()) continue;

        vector<string> f = splitFields(line);
        string cmd = f[0];

        if (cmd == "ADD" && f.size() >= 5)
        {
            try
            {
                int id = stoi(f[1]);
                string name = f[2];
                string department = f[3];
                float salary = stof(f[4]);
                addEmployee(id, name, department, salary);
            }
            catch (...)
            {
                cout << "ERROR|Invalid ID or Salary format" << endl;
                cout << "END" << endl;
            }
        }
        else if (cmd == "LIST")
        {
            displayEmployees();
        }
        else if (cmd == "SEARCH" && f.size() >= 2)
        {
            try
            {
                int id = stoi(f[1]);
                searchEmployee(id);
            }
            catch (...)
            {
                cout << "ERROR|Invalid ID format" << endl;
                cout << "END" << endl;
            }
        }
        else if (cmd == "DELETE" && f.size() >= 2)
        {
            try
            {
                int id = stoi(f[1]);
                deleteEmployee(id);
            }
            catch (...)
            {
                cout << "ERROR|Invalid ID format" << endl;
                cout << "END" << endl;
            }
        }
        else if (cmd == "EXIT")
        {
            cout << "BYE" << endl;
            cout << "END" << endl;
            cout.flush();
            break;
        }
        else
        {
            cout << "ERROR|Unknown command" << endl;
            cout << "END" << endl;
        }

        cout.flush();
    }

    // free the list on exit
    Node* ptr = head;
    while (ptr != NULL)
    {
        Node* next = ptr->next;
        delete ptr;
        ptr = next;
    }

    return 0;
}
