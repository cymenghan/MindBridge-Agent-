"""Template library and utility functions for adaptive learning."""
import uuid
import random
from datetime import datetime


# ────────────────────────────────────────────────────────────────
# Question Templates by Subject
# ────────────────────────────────────────────────────────────────

QUESTION_TEMPLATES: dict[str, list[dict]] = {
    # ── Math ──
    "linear_equations": [
        {
            "level": "easy",
            "type": "calculation",
            "content": "Solve for x: 2x + 5 = 13",
            "answer": "4",
            "hints": ["Subtract 5 from both sides.", "Then divide both sides by 2."],
            "explanation": "2x + 5 = 13 → 2x = 8 → x = 4",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "Solve for x: 3(x - 2) = 2x + 7",
            "answer": "13",
            "hints": ["Expand the left side: 3x - 6 = 2x + 7", "Subtract 2x from both sides, then add 6."],
            "explanation": "3x - 6 = 2x + 7 → x = 13",
        },
        {
            "level": "hard",
            "type": "calculation",
            "content": "Solve the system: 2x + 3y = 12 and x - y = 1",
            "answer": "x=3,y=2",
            "hints": ["From the second equation, x = y + 1.", "Substitute into the first equation."],
            "explanation": "Substitute x = y + 1 into 2(y+1) + 3y = 12 → 5y + 2 = 12 → y = 2, x = 3",
        },
    ],
    "quadratic_functions": [
        {
            "level": "easy",
            "type": "choice",
            "content": "What is the vertex of y = x^2?\nA) (0,0)\nB) (1,1)\nC) (-1,1)\nD) (2,4)",
            "answer": "A) (0,0)",
            "options": ["A) (0,0)", "B) (1,1)", "C) (-1,1)", "D) (2,4)"],
            "hints": ["The vertex form is y = a(x-h)^2 + k with vertex (h,k).", "Here h=0, k=0."],
            "explanation": "For y = x^2, the vertex is at the origin (0,0).",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "Find the roots of x^2 - 5x + 6 = 0",
            "answer": "2,3",
            "hints": ["Try factoring: look for two numbers that multiply to 6 and add to -5.", "Those numbers are -2 and -3."],
            "explanation": "x^2 - 5x + 6 = (x-2)(x-3) = 0 → x = 2 or x = 3",
        },
        {
            "level": "hard",
            "type": "calculation",
            "content": "Find the minimum value of f(x) = 2x^2 - 8x + 10",
            "answer": "2",
            "hints": ["Complete the square or use vertex formula x = -b/(2a).", "a=2, b=-8, so x = 2. Plug back in."],
            "explanation": "Vertex at x = 8/4 = 2. f(2) = 8 - 16 + 10 = 2. Minimum value is 2.",
        },
    ],
    "geometry_basics": [
        {
            "level": "easy",
            "type": "choice",
            "content": "What is the sum of interior angles in a triangle?\nA) 180°\nB) 360°\nC) 90°\nD) 270°",
            "answer": "A) 180°",
            "options": ["A) 180°", "B) 360°", "C) 90°", "D) 270°"],
            "hints": ["A triangle has 3 sides.", "The sum formula is (n-2)*180° where n=3."],
            "explanation": "Sum of interior angles = (3-2) * 180° = 180°",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "A rectangle has length 8 and width 5. Find its diagonal.",
            "answer": "9.434",
            "hints": ["Use the Pythagorean theorem: diagonal^2 = length^2 + width^2.", "d^2 = 8^2 + 5^2 = 64 + 25 = 89."],
            "explanation": "Diagonal = sqrt(8^2 + 5^2) = sqrt(89) ≈ 9.434",
        },
        {
            "level": "hard",
            "type": "proof",
            "content": "Prove that the base angles of an isosceles triangle are equal.",
            "answer": "Construct the altitude from the apex to the base, creating two congruent right triangles by SAS/HL. The corresponding angles are equal.",
            "hints": ["Draw the altitude from the vertex angle to the base.", "Show the two resulting triangles are congruent."],
            "explanation": "By drawing the altitude, we create two right triangles with equal hypotenuse (equal sides) and shared leg. By HL congruence, the triangles are congruent, so base angles are equal.",
        },
    ],
    # ── Physics ──
    "kinematics": [
        {
            "level": "easy",
            "type": "calculation",
            "content": "A car travels at 60 km/h for 2 hours. How far does it travel?",
            "answer": "120",
            "hints": ["Distance = Speed × Time.", "60 km/h × 2 h = 120 km."],
            "explanation": "Distance = 60 km/h * 2 h = 120 km",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "A ball is thrown upward at 20 m/s. How high does it go? (g = 10 m/s^2)",
            "answer": "20",
            "hints": ["Use v^2 = u^2 - 2gh. At max height, v = 0.", "0 = 20^2 - 2*10*h → h = 400/20 = 20."],
            "explanation": "Using v^2 = u^2 - 2gh, at max height v=0: 0 = 400 - 20h → h = 20 m",
        },
        {
            "level": "hard",
            "type": "calculation",
            "content": "A particle accelerates from rest at 3 m/s^2 for 4 s, then moves at constant speed for 6 s. Find total displacement.",
            "answer": "96",
            "hints": ["Phase 1: s1 = 0.5*a*t^2 = 0.5*3*16 = 24 m. Final v = a*t = 12 m/s.", "Phase 2: s2 = v*t = 12*6 = 72 m. Total = 24 + 72."],
            "explanation": "Phase 1 displacement = 0.5 * 3 * 16 = 24 m, velocity = 12 m/s. Phase 2 = 12 * 6 = 72 m. Total = 96 m",
        },
    ],
    "newton_laws": [
        {
            "level": "easy",
            "type": "choice",
            "content": "Newton's First Law is also called the law of:\nA) Gravity\nB) Inertia\nC) Acceleration\nD) Action-Reaction",
            "answer": "B) Inertia",
            "options": ["A) Gravity", "B) Inertia", "C) Acceleration", "D) Action-Reaction"],
            "hints": ["It states that an object at rest stays at rest unless acted upon.", "This property is called inertia."],
            "explanation": "Newton's First Law is the law of inertia — objects resist changes to their motion.",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "A 5 kg object accelerates at 4 m/s^2. What is the net force?",
            "answer": "20",
            "hints": ["Use Newton's Second Law: F = ma.", "F = 5 kg * 4 m/s^2 = 20 N."],
            "explanation": "F = ma = 5 * 4 = 20 N",
        },
        {
            "level": "hard",
            "type": "calculation",
            "content": "Two masses (3 kg and 7 kg) are connected by a string over a frictionless pulley. Find the acceleration.",
            "answer": "4",
            "hints": ["Net force = (7-3)*g = 4g. Total mass = 10 kg.", "a = F_net / m_total = 4g/10 = 0.4g ≈ 4 m/s^2 (using g=10)."],
            "explanation": "Net force = (7-3)*10 = 40 N. Total mass = 10 kg. a = 40/10 = 4 m/s^2",
        },
    ],
    "energy": [
        {
            "level": "easy",
            "type": "choice",
            "content": "What is the SI unit of energy?\nA) Watt\nB) Joule\nC) Newton\nD) Pascal",
            "answer": "B) Joule",
            "options": ["A) Watt", "B) Joule", "C) Newton", "D) Pascal"],
            "hints": ["Energy is measured in the same unit as work.", "Work = Force × Distance."],
            "explanation": "The SI unit of energy is the Joule (J), equal to 1 N·m.",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "A 2 kg object is lifted to a height of 10 m. Find its gravitational potential energy. (g=10 m/s^2)",
            "answer": "200",
            "hints": ["PE = mgh.", "PE = 2 * 10 * 10 = 200 J."],
            "explanation": "Gravitational PE = mgh = 2 * 10 * 10 = 200 J",
        },
        {
            "level": "hard",
            "type": "calculation",
            "content": "A spring (k=200 N/m) is compressed by 0.3 m. Find the elastic potential energy stored.",
            "answer": "9",
            "hints": ["Elastic PE = 0.5 * k * x^2.", "PE = 0.5 * 200 * 0.09 = 9 J."],
            "explanation": "PE = 0.5 * k * x^2 = 0.5 * 200 * 0.3^2 = 100 * 0.09 = 9 J",
        },
    ],
    # ── English ──
    "reading_comprehension": [
        {
            "level": "easy",
            "type": "choice",
            "content": "Read: 'The cat sat on the mat.' Where did the cat sit?\nA) On the chair\nB) On the mat\nC) On the bed\nD) On the floor",
            "answer": "B) On the mat",
            "options": ["A) On the chair", "B) On the mat", "C) On the bed", "D) On the floor"],
            "hints": ["Look for the object after 'on the'.", "The sentence says 'on the mat'."],
            "explanation": "The text explicitly states: 'The cat sat on the mat.'",
        },
        {
            "level": "medium",
            "type": "choice",
            "content": "Read: 'She was over the moon when she heard the news.' What does 'over the moon' mean?\nA) Angry\nB) Very happy\nC) Confused\nD) Tired",
            "answer": "B) Very happy",
            "options": ["A) Angry", "B) Very happy", "C) Confused", "D) Tired"],
            "hints": ["'Over the moon' is an idiom.", "It means extremely happy or delighted."],
            "explanation": "'Over the moon' is an English idiom meaning extremely happy or delighted.",
        },
        {
            "level": "hard",
            "type": "fill_blank",
            "content": "Fill in the blank: 'Despite the rain, they _______ to finish the race.'",
            "answer": "managed",
            "hints": ["We need a verb that shows success despite difficulty.", "'Managed to' fits this context."],
            "explanation": "'Managed to' indicates they succeeded in finishing despite the difficulty.",
        },
    ],
    "grammar_fill_blank": [
        {
            "level": "easy",
            "type": "fill_blank",
            "content": "Fill in the blank: 'She ___ to the store every day.'",
            "answer": "goes",
            "hints": ["Subject is third-person singular.", "Use the -s form of the verb."],
            "explanation": "Third-person singular present simple: 'She goes'.",
        },
        {
            "level": "medium",
            "type": "fill_blank",
            "content": "Fill in the blank: 'If I ___ rich, I would travel the world.'",
            "answer": "were",
            "hints": ["This is a second conditional sentence.", "Use 'were' for hypothetical situations."],
            "explanation": "Second conditional: If + past simple, would + base verb. 'If I were rich...'",
        },
        {
            "level": "hard",
            "type": "fill_blank",
            "content": "Fill in the blank: 'By next year, she ___ her degree.'",
            "answer": "will have completed",
            "hints": ["'By next year' indicates a future completion time.", "Use future perfect: will have + past participle."],
            "explanation": "Future perfect tense: 'will have completed' — action completed before a future point.",
        },
    ],
    "translation": [
        {
            "level": "easy",
            "type": "fill_blank",
            "content": "Translate to English: '你好，世界。'",
            "answer": "Hello, world.",
            "hints": ["'你好' is a common greeting.", "'世界' means world."],
            "explanation": "Direct translation: 'Hello, world.'",
        },
        {
            "level": "medium",
            "type": "fill_blank",
            "content": "Translate to English: '时间就是金钱。'",
            "answer": "Time is money.",
            "hints": ["'时间' means time.", "'金钱' means money."],
            "explanation": "This is a direct equivalent of the English proverb.",
        },
        {
            "level": "hard",
            "type": "fill_blank",
            "content": "Translate to English: '千里之行，始于足下。'",
            "answer": "A journey of a thousand miles begins with a single step.",
            "hints": ["This is a famous proverb.", "Think of how to express 'beginning with small steps' in English."],
            "explanation": "Literal translation: 'A journey of a thousand miles begins with the first step.'",
        },
    ],
    # ── Programming ──
    "loops": [
        {
            "level": "easy",
            "type": "choice",
            "content": "What is the output of: for i in range(3): print(i)\nA) 1 2 3\nB) 0 1 2\nC) 0 1 2 3\nD) Error",
            "answer": "B) 0 1 2",
            "options": ["A) 1 2 3", "B) 0 1 2", "C) 0 1 2 3", "D) Error"],
            "hints": ["range(3) generates 0, 1, 2.", "It starts at 0 and stops before 3."],
            "explanation": "range(3) yields 0, 1, 2. The output is 0 1 2.",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "Write the sum of the first 10 positive integers using a for loop. What is the result?",
            "answer": "55",
            "hints": ["Sum = 1 + 2 + ... + 10.", "Use the formula n(n+1)/2 or a loop."],
            "explanation": "Sum = 1+2+...+10 = 10*11/2 = 55",
        },
        {
            "level": "hard",
            "type": "calculation",
            "content": "What is the time complexity of a nested for loop where both loops run n times?",
            "answer": "O(n^2)",
            "hints": ["The outer loop runs n times.", "For each outer iteration, the inner loop runs n times. Total = n * n."],
            "explanation": "Nested loops both running n times result in O(n^2) time complexity.",
        },
    ],
    "functions": [
        {
            "level": "easy",
            "type": "choice",
            "content": "What keyword is used to define a function in Python?\nA) func\nB) def\nC) function\nD) define",
            "answer": "B) def",
            "options": ["A) func", "B) def", "C) function", "D) define"],
            "hints": ["Python uses a short keyword.", "It is 'def'."],
            "explanation": "In Python, functions are defined using the 'def' keyword.",
        },
        {
            "level": "medium",
            "type": "calculation",
            "content": "What does this function return? def f(x): return x * x; f(5)",
            "answer": "25",
            "hints": ["The function squares its input.", "5 * 5 = 25."],
            "explanation": "f(x) = x^2. f(5) = 25.",
        },
        {
            "level": "hard",
            "type": "fill_blank",
            "content": "Fill in: A function that calls itself is called a _______ function.",
            "answer": "recursive",
            "hints": ["Think of functions that refer to themselves within their body.", "This is a fundamental concept in computer science."],
            "explanation": "A recursive function calls itself, typically with a base case to terminate.",
        },
    ],
    "data_structures": [
        {
            "level": "easy",
            "type": "choice",
            "content": "Which data structure uses LIFO (Last In First Out)?\nA) Queue\nB) Stack\nC) Array\nD) Linked List",
            "answer": "B) Stack",
            "options": ["A) Queue", "B) Stack", "C) Array", "D) Linked List"],
            "hints": ["LIFO means the last element added is the first removed.", "A stack operates this way."],
            "explanation": "A Stack follows LIFO principle. Queue follows FIFO.",
        },
        {
            "level": "medium",
            "type": "choice",
            "content": "What is the average time complexity to search in a balanced BST?\nA) O(1)\nB) O(log n)\nC) O(n)\nD) O(n^2)",
            "answer": "B) O(log n)",
            "options": ["A) O(1)", "B) O(log n)", "C) O(n)", "D) O(n^2)"],
            "hints": ["A balanced BST splits the search space in half each step.", "This gives logarithmic complexity."],
            "explanation": "In a balanced BST, each comparison eliminates half the remaining nodes: O(log n).",
        },
        {
            "level": "hard",
            "type": "fill_blank",
            "content": "In a hash table, a _______ occurs when two keys map to the same index.",
            "answer": "collision",
            "hints": ["This is a common issue in hash-based data structures.", "It happens when the hash function produces the same output for different inputs."],
            "explanation": "A collision occurs when two different keys hash to the same index. Resolution methods include chaining and open addressing.",
        },
    ],
    # ── Generic fallback ──
    "generic": [
        {
            "level": "easy",
            "type": "choice",
            "content": "What is the capital of France?\nA) London\nB) Berlin\nC) Paris\nD) Rome",
            "answer": "C) Paris",
            "options": ["A) London", "B) Berlin", "C) Paris", "D) Rome"],
            "hints": ["It is known as the City of Light.", "The Eiffel Tower is located there."],
            "explanation": "Paris is the capital of France.",
        },
    ],
}


# ────────────────────────────────────────────────────────────────
# Explanation Templates
# ────────────────────────────────────────────────────────────────

EXPLANATION_TEMPLATES: dict[str, list[str]] = {
    "linear_equations": [
        "To solve linear equations, isolate the variable by performing the same operation on both sides. {topic} builds on basic algebra.",
        "Key steps: expand brackets, collect like terms, isolate the unknown. Practice with {difficulty} level problems.",
    ],
    "quadratic_functions": [
        "Quadratic functions have the form f(x) = ax^2 + bx + c. The vertex, roots, and axis of symmetry are key features.",
        "You can solve quadratics by factoring, completing the square, or using the quadratic formula.",
    ],
    "geometry_basics": [
        "Geometry studies shapes, sizes, and spatial relationships. Start with definitions of points, lines, and angles.",
        "Theorems like Pythagorean theorem and triangle angle sum are fundamental building blocks.",
    ],
    "kinematics": [
        "Kinematics describes motion without considering forces. Key equations relate displacement, velocity, acceleration, and time.",
        "Remember: v = u + at, s = ut + 0.5at^2, v^2 = u^2 + 2as.",
    ],
    "newton_laws": [
        "Newton's three laws form the foundation of classical mechanics: inertia, F=ma, and action-reaction.",
        "Free-body diagrams are essential tools for applying Newton's laws to problems.",
    ],
    "energy": [
        "Energy comes in many forms: kinetic, potential, thermal, etc. The law of conservation of energy is fundamental.",
        "Work-Energy theorem: net work done equals change in kinetic energy.",
    ],
    "reading_comprehension": [
        "Active reading involves identifying the main idea, supporting details, and author's tone.",
        "Look for context clues when encountering unfamiliar vocabulary.",
    ],
    "grammar_fill_blank": [
        "Grammar rules govern how words combine to form sentences. Focus on subject-verb agreement and tense consistency.",
        "Conditional sentences have specific patterns: zero, first, second, third, and mixed conditionals.",
    ],
    "translation": [
        "Good translation requires understanding both source and target language nuances.",
        "Literal translation often fails; aim for equivalence of meaning rather than word-for-word matching.",
    ],
    "loops": [
        "Loops allow repeated execution of code. Common types: for, while, do-while.",
        "Always ensure your loop has a termination condition to avoid infinite loops.",
    ],
    "functions": [
        "Functions encapsulate reusable logic. Key concepts: parameters, return values, scope, recursion.",
        "Abstraction through functions makes code modular, testable, and maintainable.",
    ],
    "data_structures": [
        "Data structures organize data efficiently. Choose based on access patterns: arrays for index access, trees for sorted data, hash tables for lookups.",
        "Time and space complexity analysis helps select the right structure for the problem.",
    ],
    "generic": [
        "Understanding the fundamentals is key to mastering {topic}.",
        "Practice with varied {difficulty} level problems to build fluency.",
    ],
}


# ────────────────────────────────────────────────────────────────
# Hint Templates
# ────────────────────────────────────────────────────────────────

HINT_TEMPLATES: dict[str, list[str]] = {
    "linear_equations": [
        "Remember to perform the same operation on both sides of the equation.",
        "Check your answer by substituting it back into the original equation.",
        "If there are fractions, try multiplying both sides by the common denominator first.",
    ],
    "quadratic_functions": [
        "The quadratic formula always works: x = (-b ± sqrt(b^2 - 4ac)) / (2a).",
        "Check the discriminant (b^2 - 4ac) to determine the number of real roots.",
        "Completing the square can help find the vertex form directly.",
    ],
    "geometry_basics": [
        "Draw a diagram and label all known quantities.",
        "Look for special triangles (right, isosceles, equilateral) that simplify the problem.",
        "The Pythagorean theorem applies only to right triangles.",
    ],
    "kinematics": [
        "List known variables and identify what you need to find.",
        "Choose the kinematic equation that omits the unknown you don't need.",
        "Pay attention to signs: upward is usually positive, downward negative.",
    ],
    "newton_laws": [
        "Draw a free-body diagram for each object in the system.",
        "Remember: action and reaction forces act on different bodies.",
        "F=ma: net force causes acceleration in the direction of the net force.",
    ],
    "energy": [
        "Identify all forms of energy at the initial and final states.",
        "If non-conservative forces are absent, total mechanical energy is conserved.",
        "Work done by a force = force × displacement in the direction of force.",
    ],
    "reading_comprehension": [
        "Read the question first, then scan the passage for relevant information.",
        "The main idea is often in the first or last sentence of a paragraph.",
        "Eliminate obviously wrong options to narrow down choices.",
    ],
    "grammar_fill_blank": [
        "Identify the subject and check agreement with the verb.",
        "Look for time markers to determine the correct tense.",
        "If it's a conditional, check which type (zero, first, second, third) it is.",
    ],
    "translation": [
        "Understand the source text fully before translating.",
        "Consider cultural context when choosing equivalent expressions.",
        "Read your translation aloud to check for natural flow.",
    ],
    "loops": [
        "Trace the loop with small values of n to verify behavior.",
        "Check boundary conditions: first iteration and last iteration.",
        "Make sure the loop variable is properly updated each iteration.",
    ],
    "functions": [
        "Identify inputs (parameters) and expected output (return value).",
        "Test your function with edge cases: empty input, single element, maximum values.",
        "For recursive functions, always define a clear base case.",
    ],
    "data_structures": [
        "Consider what operations you need: insertion, deletion, search, traversal.",
        "Compare time/space complexity of different structures for your use case.",
        "Think about whether order matters and whether duplicates are allowed.",
    ],
    "generic": [
        "Take a deep breath and re-read the problem carefully.",
        "Break the problem into smaller, manageable parts.",
        "Review related concepts in {topic} before attempting again.",
    ],
}


# ────────────────────────────────────────────────────────────────
# FAQ Templates (>= 20 items)
# ────────────────────────────────────────────────────────────────

FAQ_TEMPLATES: list[dict] = [
    {
        "keywords": ["how", "start", "begin", "learn", "get started"],
        "response": "To get started with {topic}, begin with the fundamentals. Read the introductory material, then attempt the easy-level practice questions. If you need help, ask me anytime!",
    },
    {
        "keywords": ["difficult", "hard", "struggling", "stuck", "can't understand"],
        "response": "It's completely normal to find {topic} challenging! Try reviewing the prerequisite topics first, use the hints provided with each question, and break problems into smaller steps. Persistence is key.",
    },
    {
        "keywords": ["hint", "help", "clue", "tip", "how to solve"],
        "response": "Sure! For {topic}, here are some general hints: 1) Identify what is given and what you need to find. 2) Recall relevant formulas or rules. 3) Work step-by-step and check your units. Would you like a more specific hint?",
    },
    {
        "keywords": ["wrong", "incorrect", "mistake", "error", "why wrong"],
        "response": "Let's analyze your mistake. Common errors in {topic} include: misreading the question, arithmetic errors, or applying the wrong formula. Review the explanation and try a similar problem to reinforce the concept.",
    },
    {
        "keywords": ["next", "what next", "continue", "progress", "advance"],
        "response": "Great enthusiasm! To continue in {topic}, complete the current milestone with at least 75% accuracy. The system will then automatically advance you to the next concept in your learning path.",
    },
    {
        "keywords": ["review", "redo", "practice more", "again", "repeat"],
        "response": "Spaced repetition is powerful! I'll add a review session for {topic} to your schedule. Focus on the types of problems you found most difficult during your first attempt.",
    },
    {
        "keywords": ["test", "exam", "quiz", "assessment", "grade"],
        "response": "Quizzes are built into your learning path as milestones. When you reach a milestone in {topic}, you'll complete a short assessment. Your mastery level determines whether you advance or get additional practice.",
    },
    {
        "keywords": ["time", "how long", "duration", "estimate", "minutes"],
        "response": "Each topic in {topic} has an estimated time based on difficulty. Easy problems take ~2 minutes, medium ~5 minutes, and hard ~10 minutes. Take your time—accuracy matters more than speed while learning.",
    },
    {
        "keywords": ["prerequisite", "before", "need to know", "foundation", "base"],
        "response": "Each topic in {topic} builds on earlier concepts. Check your learning path to see prerequisites. The system will automatically recommend review topics if gaps are detected in your knowledge.",
    },
    {
        "keywords": ["formula", "equation", "rule", "theorem", "law"],
        "response": "Key formulas for {topic} are available in the explanation panel. I recommend deriving them at least once to understand why they work, rather than memorizing blindly.",
    },
    {
        "keywords": ["real world", "application", "use", "practical", "example"],
        "response": "{topic} has many real-world applications! Look for the 'Applied Examples' section in the explanation. Understanding applications often makes abstract concepts much clearer.",
    },
    {
        "keywords": ["bored", "easy", "too simple", "slow", "fast"],
        "response": "If {topic} feels too easy, that's a sign you're ready for harder problems! The system will increase difficulty or suggest skipping ahead once you consistently score above 90%.",
    },
    {
        "keywords": ["forget", "remember", "memory", "retention", "memorize"],
        "response": "Forgetting is part of learning! The best way to retain {topic} is active recall: close the book and solve problems from memory. Spaced repetition and teaching others also help immensely.",
    },
    {
        "keywords": ["anxiety", "nervous", "stress", "scared", "worried"],
        "response": "Learning anxiety is real and common. Remember: this is a safe space to make mistakes. Every error is valuable feedback. Take breaks, breathe, and celebrate small wins in {topic}.",
    },
    {
        "keywords": ["compare", "difference", "versus", "vs", "same"],
        "response": "Comparing concepts is a great learning strategy! For {topic}, create a comparison table listing similarities and differences. This active processing deepens understanding.",
    },
    {
        "keywords": ["resource", "material", "book", "video", "link"],
        "response": "This system generates adaptive resources for {topic} based on your profile. If you need external references, I can recommend materials matched to your learning style: visual, auditory, or kinesthetic.",
    },
    {
        "keywords": ["history", "log", "record", "progress", "track"],
        "response": "Your full learning history for {topic} is tracked in the state manager. You can view it through the system status menu. It includes every answer, time spent, and mastery score.",
    },
    {
        "keywords": ["speed", "fast", "quick", "slow", "pace"],
        "response": "Everyone learns at their own pace. The system adapts to yours. In {topic}, focus on understanding over speed. Speed comes naturally with mastery and practice.",
    },
    {
        "keywords": ["group", "team", "peer", "study", "together"],
        "response": "Collaborative learning is powerful! While this is a personalized system, discussing {topic} with peers can expose you to different problem-solving approaches. Consider forming a study group.",
    },
    {
        "keywords": ["goal", "target", "objective", "aim", "plan"],
        "response": "Your learning goals for {topic} guide the path generation. You can view and update goals through the system status. Clear, specific goals help the system tailor content more effectively.",
    },
    {
        "keywords": ["feedback", "improve", "better", "how to improve", "weak"],
        "response": "To improve in {topic}: 1) Focus on weak areas highlighted in your profile. 2) Review incorrect answers before moving on. 3) Use hints sparingly to build independent problem-solving skills.",
    },
    {
        "keywords": ["shortcut", "trick", "quick way", "fast method", "hack"],
        "response": "There are useful shortcuts in {topic}, but only after you understand the fundamentals! Shortcuts without understanding lead to errors. Master the basics first, then look for patterns.",
    },
]


# ────────────────────────────────────────────────────────────────
# Utility Functions
# ────────────────────────────────────────────────────────────────


def render_template(template: str, params: dict) -> str:
    """Simple string template rendering: replace {key} with params[key]."""
    result = template
    for key, value in params.items():
        result = result.replace("{" + key + "}", str(value))
    return result


def difficulty_to_level(difficulty: float) -> str:
    """Convert a difficulty float (0-1) to level string."""
    if difficulty < 0.33:
        return "easy"
    elif difficulty < 0.67:
        return "medium"
    else:
        return "hard"


def generate_id(prefix: str = "id") -> str:
    """Generate a unique ID with the given prefix."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def timestamp_now() -> str:
    """Return current timestamp as ISO format string."""
    return datetime.now().isoformat()
