Console.WriteLine("Hello, Ahmad!");


string firstFriend = "          Maria             ";
string secondFriend = "    Alex    ";

string friends = $"My friends are {firstFriend.Trim()} and {secondFriend.Trim()}.";

// Console.WriteLine(friends);
// Console.WriteLine(friends.Replace("Alex", "Damian"));
// Console.WriteLine(friends);

// Console.WriteLine(friends);
// friends = friends.Replace("Alex", "Damian");
// Console.WriteLine(friends);

Console.WriteLine(friends.Contains("Maria"));
Console.WriteLine(friends.ToUpper());
Console.WriteLine(friends.Length);


Console.WriteLine(friends.StartsWith("My"));


int a = 18;
int b = 6;
int c = a + b;
Console.WriteLine($"The sum of {a} and {b} is {c}.");


