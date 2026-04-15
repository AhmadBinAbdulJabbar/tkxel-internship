// // Console.WriteLine("Hello, World!");
// string aFriend = "Bill";
// Console.WriteLine(aFriend);
// Console.WriteLine("Hello " + aFriend);
// Console.WriteLine($"Hello {aFriend}");

// string firstFriend = "Maria";
// string secondFriend = "Sage";
// Console.WriteLine($"My friends are {firstFriend} and {secondFriend}");


// Console.WriteLine($"The name {firstFriend} has {firstFriend.Length} letters.");
// Console.WriteLine($"The name {secondFriend} has {secondFriend.Length} letters.");

// string greeting = "      Hello World!       ";
// Console.WriteLine($"[{greeting}]");

// string trimmedGreeting = greeting.TrimStart();
// Console.WriteLine($"[{trimmedGreeting}]");

// trimmedGreeting = greeting.TrimEnd();
// Console.WriteLine($"[{trimmedGreeting}]");

// trimmedGreeting = greeting.Trim();
// Console.WriteLine($"[{trimmedGreeting}]");

// string sayHello = "Hello World!";
// bool containsHello = sayHello.Contains("Hello");
// Console.WriteLine($"Does \"{sayHello}\" contain \"Hello\"? {containsHello}");

// sayHello = sayHello.Replace("Hello", "Greetings");
// Console.WriteLine(sayHello);

// Console.WriteLine(sayHello.ToUpper());
// Console.WriteLine(sayHello.ToLower());

// string songLyrics = "You say goodbye, and I say hello";
// int index = songLyrics.IndexOf("goodbye");
// Console.WriteLine(songLyrics.Contains("goodbye"));

// int a = 18;
// int b = 6;
// int c = a + b;
// Console.WriteLine(c);


// // subtraction
// c = a - b;
// Console.WriteLine(c);

// // multiplication
// c = a * b;
// Console.WriteLine(c);

// // division
// c = a / b;
// Console.WriteLine(c);

// WorkWithIntegers();

// int a = 5;
// int b = 4;
// int c = 2;
// int d = a + b * c;
// Console.WriteLine(d);

// d = (a + b) * c;
// Console.WriteLine(d);

// d = (a + b) - 6 * c + (12 * 4) / 3 + 12;
// Console.WriteLine(d);

// int e = 7;
// int f = 4;
// int g = 3;
// int h = (e + f) / g;
// Console.WriteLine(h);


// WorkWithIntegers();
// OrderPrecedence();

using System.IO.Enumeration;

void WorkWithIntegers()
{
    int a = 18;
    int b = 6;
    int c = a + b;
    Console.WriteLine(c);


    // subtraction
    c = a - b;
    Console.WriteLine(c);

    // multiplication
    c = a * b;
    Console.WriteLine(c);

    // division
    c = a / b;
    Console.WriteLine(c);
}

void OrderPrecedence()
{
    int a = 5;
    int b = 4;
    int c = 2;
    int d = a + b * c;
    Console.WriteLine(d);

    d = (a + b) * c;
    Console.WriteLine(d);

    d = (a + b) - 6 * c + (12 * 4) / 3 + 12;
    Console.WriteLine(d);

    int e = 7;
    int f = 4;
    int g = 3;
    int h = (e + f) / g;
    Console.WriteLine(h);
}

// int a = 7;
// int b = 4;
// int c = 3;
// int d = (a + b) / c;
// int e = (a + b) % c;
// Console.WriteLine($"quotient: {d}");
// Console.WriteLine($"remainder: {e}");

// int max = int.MaxValue;
// int min = int.MinValue;
// Console.WriteLine($"The range of integers is {min} to {max}");

// int what = max + 3;
// Console.WriteLine($"An example of overflow: {what}");

// double a = 5;
// double b = 4;
// double c = 2;
// double d = (a + b) / c;
// Console.WriteLine(d);

// double a = 19;
// double b = 23;
// double c = 8;
// double d = (a + b) / c;
// Console.WriteLine(d);


// double max = double.MaxValue;
// double min = double.MinValue;
// Console.WriteLine($"The range of double is {min} to {max}");


// double third = 1.0 / 3.0;
// Console.WriteLine(third);


// // decimal min = decimal.MinValue;
// // decimal max = decimal.MaxValue;
// // Console.WriteLine($"The range of the decimal type is {min} to {max}");

// double a = 1.0;
// double b = 3.0;
// Console.WriteLine(a / b);

// decimal c = 1.0M;
// decimal d = 3.0M;
// Console.WriteLine(c / d);

// double radius = 2.50;
// double area = Math.PI * radius * radius;
// Console.WriteLine(area);


// exercise 

// string text = " i love programming ";
// text = text.Trim();
// text = text.ToUpper();
// text = text.Replace("PROGRAMMING", "C#");
// Console.WriteLine(text);

// string text = "   i love programming   ".Trim().ToUpper().Replace("PROGRAMMING", "C#");
// Console.WriteLine(text); // Outputs: I LOVE C#


// string email = "  Ahmad@Gmail.com  ";
// string cleaned = email.Trim().ToLower();
// bool result = cleaned.EndsWith("@gmail.com");
// Console.WriteLine(result);


// string name = Console.ReadLine();
// name =name.Trim().Substring(0,1).ToUpper() + name.Trim().Substring(1).ToLower();
// Console.WriteLine(name);

// string FileName = "Report.pdf";
// bool isPDF = FileName.EndsWith(".pdf");
// Console.WriteLine($"Is the file a PDF? {isPDF}");

// string fullName = "Ahmad Jabbar";
// string indexOfSpace = fullName.IndexOf(' ');
// string firstName = fullName.Substring(0, indexOfSpace);
// Console.WriteLine(firstName);

// task1: 
double radius = 2.50;
double area = Math.PI * radius * radius;
Console.WriteLine($"The area of a circle with a radius of {radius} is {area}");

int input = 5000;
int output = 4850;
decimal eff = ((decimal)output / (decimal)input) * 100M;
Console.WriteLine($"The efficiency is {eff}%");

void CalculateVoltage(int wattage, int amps)
{
    double voltage = (double)wattage / (double)amps;
    Console.WriteLine($"The voltage is {voltage} volts.");
}

CalculateVoltage(240, 10);

// task2:
void checkEfficiency(double eff, double threshold)
{
    bool isEfficient = eff >= threshold;
    Console.WriteLine($"Is the process efficient? {isEfficient}");
    
}


