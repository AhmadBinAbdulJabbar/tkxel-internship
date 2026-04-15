List<string> names = ["<name>", "Ana", "Felipe"];
foreach (var name in names)
{
    Console.WriteLine($"Hello {name.ToUpper()}!");
}

Console.WriteLine($"Total names: {names.Count}");

names.Add("Maria");
names.Add("Bill");
names.Remove("Ana");
Console.WriteLine($"Total names after additions: {names.Count}");

Console.WriteLine($"My name is {names[0]}.");
Console.WriteLine($"I've added {names[2]} and {names[3]} to the list.");

var index = names.IndexOf("Felipe");
if (index == -1)
{
    Console.WriteLine($"When an item is not found, IndexOf returns {index}");
}
else
{
    Console.WriteLine($"The name {names[index]} is at index {index}");
}

index = names.IndexOf("Not Found");
if (index == -1)
{
    Console.WriteLine($"When an item is not found, IndexOf returns {index}");
}
else
{
    Console.WriteLine($"The name {names[index]} is at index {index}");
}

names.Sort();
foreach (var name in names)
{
    Console.WriteLine($"Hello {name.ToUpper()}!");
}

List<int> fibonacciNumbers = [1,1];

// var previous = fibonacciNumbers[fibonacciNumbers.Count - 1];
// var previous2 = fibonacciNumbers[fibonacciNumbers.Count - 2];

// fibonacciNumbers.Add(previous + previous2);

while (fibonacciNumbers.Count < 20)
{
    var previous = fibonacciNumbers[fibonacciNumbers.Count - 1];
    var previous2 = fibonacciNumbers[fibonacciNumbers.Count - 2];
    fibonacciNumbers.Add(previous + previous2);
}

foreach (var item in fibonacciNumbers)
{
    Console.WriteLine(item);
}


// Task1:
List<string> brands = ["Aiko", "SolarMax", "Longi"];
brands.Remove("SolarMax");

Console.WriteLine($"Brands list contains {brands.Count} items.");


// Task2: 
List<string> namesList = ["Ahmad", "Jabbar", "Maira"];
if (namesList.IndexOf("Jabbar") != -1)
{
    Console.WriteLine($"Jabbar is at index {namesList.IndexOf("Jabbar")}");
}

namesList.Sort();
foreach (var name in namesList)
{
    Console.WriteLine($"{name}");
}