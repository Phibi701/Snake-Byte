#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <sstream>
using namespace std;

// Linked list stores the snake's body segments.
struct Node {
    int x, y;
    Node* next;

    Node(int px, int py) : x(px), y(py), next(nullptr) {}
};

class SnakeList {
    Node* head;

public:
    SnakeList() : head(nullptr) {}

    void insertAtEnd(int x, int y) {
        Node* n = new Node(x, y);

        if (!head) {
            head = n;
            return;
        }

        Node* p = head;

        while (p->next)
            p = p->next;

        p->next = n;
    }

    bool hasSelfCollision() const {
        if (!head) return false;

        Node* p = head->next;

        while (p) {
            if (p->x == head->x && p->y == head->y)
                return true;

            p = p->next;
        }

        return false;
    }

    ~SnakeList() {
        while (head) {
            Node* p = head;
            head = head->next;
            delete p;
        }
    }
};

// Binary search tree stores game scores.
struct TreeNode {
    int score;
    TreeNode *left, *right;

    TreeNode(int s) : score(s), left(nullptr), right(nullptr) {}
};

class ScoreBST {
    TreeNode* root;

    TreeNode* insertNode(TreeNode* p, int score) {
        if (!p) return new TreeNode(score);

        if (score < p->score)
            p->left = insertNode(p->left, score);
        else
            p->right = insertNode(p->right, score);

        return p;
    }

    void inorder(TreeNode* p, vector<int>& values) const {
        if (!p) return;

        inorder(p->left, values);
        values.push_back(p->score);
        inorder(p->right, values);
    }

    void destroy(TreeNode* p) {
        if (!p) return;

        destroy(p->left);
        destroy(p->right);
        delete p;
    }

public:
    ScoreBST() : root(nullptr) {}

    void insert(int score) {
        root = insertNode(root, score);
    }

    vector<int> descendingScores() const {
        vector<int> values, result;

        inorder(root, values);

        for (int i = (int)values.size() - 1; i >= 0; --i)
            result.push_back(values[i]);

        return result;
    }

    ~ScoreBST() {
        destroy(root);
    }
};

// Read scores and return them in descending order.
string getScores() {
    ScoreBST tree;

    ifstream in("scores.txt");
    int score;

    while (in >> score)
        tree.insert(score);

    vector<int> scores = tree.descendingScores();

    string result;

    for (size_t i = 0; i < scores.size(); ++i) {
        if (i) result += ",";
        result += to_string(scores[i]);
    }

    return result;
}

// Add a new score to the file.
void addScore(int score) {
    ofstream out("scores.txt", ios::app);

    if (out)
        out << score << '\n';
}

// Process one request from Python.
string processCommand(const string& line) {
    istringstream input(line);

    string command;
    input >> command;

    if (command == "check") {
        SnakeList snake;
        string point;

        while (input >> point) {
            size_t comma = point.find(',');

            if (comma == string::npos)
                continue;

            int x = stoi(point.substr(0, comma));
            int y = stoi(point.substr(comma + 1));

            snake.insertAtEnd(x, y);
        }

        return snake.hasSelfCollision() ? "1" : "0";
    }

    if (command == "addscore") {
        int score;

        if (!(input >> score))
            return "ERROR";

        addScore(score);
        return getScores();
    }

    if (command == "scores") {
        return getScores();
    }

    return "ERROR";
}

int main(int argc, char* argv[]) {

    // Persistent server mode.
    // The program stays open and handles multiple requests.
    if (argc >= 2 && string(argv[1]) == "server") {

        string line;

        while (getline(cin, line)) {
            string result = processCommand(line);

            cout << result << '\n';
            cout.flush();
        }

        return 0;
    }

    // Original command-line mode is retained.
    if (argc < 2) return 1;

    string command = argv[1];

    if (command == "check") {
        string line = "check";

        for (int i = 2; i < argc; ++i) {
            line += " ";
            line += argv[i];
        }

        cout << processCommand(line);
        return 0;
    }

    if (command == "addscore") {
        if (argc < 3) return 1;

        cout << processCommand(
            string("addscore ") + argv[2]
        );

        return 0;
    }

    if (command == "scores") {
        cout << getScores();
        return 0;
    }

    return 1;
}