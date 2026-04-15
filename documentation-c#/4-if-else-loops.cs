// Practice Problems (The Logic Challenge)
// Let's test your understanding of how these combine!

// Task 1: The Solar Safety Switch
// Write a method CheckVoltage(int voltage) that:

// If voltage is between 200 and 240 (inclusive), print "Voltage is Stable."

// Otherwise, if voltage > 240, print "Warning: High Voltage!"

// Otherwise, print "Warning: Low Voltage!" (Hint: Use if, else if, and else!)


// using System;

// void CheckVoltage(int voltage)
// {
//     if(voltage > 200 && voltage < 240)
//     {
//         Console.WriteLine("Voltage is Stable.");
//     }
//     else if (voltage > 240)
//     {
//         Console.WriteLine("Warning: High Voltage!");   
//     }
//     else
//     {
//         Console.WriteLine("Warning: Low Voltage!");   
//     }
// }

// CheckVoltage(250);


// // Task 2: The Loop Predictor
// // What will be the last number printed by this loop?

// // C#
// for (int i = 1; i < 10; i = i + 2)
// {
//     Console.WriteLine(i);
// }


// // 9


// // Task 3: The "Sum" Challenge
// // The tutorial showed you how to sum numbers divisible by 3 from 1 to 20. Now, try to write a loop that:

// // Loops from 1 to 50.

// // Calculates the sum of only the even numbers.

// // Prints the final sum.

// bool isEven(int num)
// {
//     if (num % 2 == 0) return true;
//     else return false;
// }


// int sumEven(int max)
// {
//     int sum = 0;
//     for (int i = 1; i < max; i++)
//     {
//         if(isEven(i)) sum += i;
//     }

//     return sum;
// }


// Console.WriteLine($"The sum of first 50 even numbers is {sumEven(50)}");


// Practice Problems (Job Interview Prep)
// Task 1: The Safety Logic
// Write a method that takes an int current (Amps). If it's over 10 and the bool isDaylight is true, print "Charging Battery." If it's over 10 but not daylight, print "Checking Grid."


using System;

void Safety(int current, bool isDaylight)
{
    if(current > 10 && isDaylight) Console.WriteLine("Charging Battery.");
    else if(current > 10 && !isDaylight) Console.WriteLine("Checking Grid.");
}

Safety(12, true);
Safety(12, false);


// Task 2: The Nested Challenge
// Use a nested for loop to print a multiplication table for the numbers 1 through 5.

// Output should look like:

// 1 * 1 = 1 ... 1 * 5 = 5

// 2 * 1 = 2 ... 2 * 5 = 10

for (int i = 1; i <= 5; i++)
{
    Console.WriteLine($"The Table of {i} is ...");
    for (int j = 0; j <= 5; j++)
    {
        Console.WriteLine($"{i} * {j} = {i * j}");
    }
    Console.WriteLine();
}


// Task 3: The Sum (Divisible by 3 and 5)
// Write a loop from 1 to 100. Calculate the sum of numbers that are divisible by both 3 and 5. (Hint: Remember the modulo % operator from the numbers tutorial.)

int sumNumbers = 0;
for (int i = 1; i <= 100; i++)
{
    if (i % 3 == 0 && i % 5 == 0)
    {
        sumNumbers += i;
    }
}

Console.WriteLine($"The sum of numbers that are divisible by both 3 and 5 between 1 to 100 is: {sumNumbers}");



// Try solving these! Once you do, we can move on to Collections (Lists/Arrays) or Object-Oriented Programming (Classes/Inheritance), which are the "Big Boss" topics for your interview. Which one should we do next?

