// var pt = (X: 1, Y: 2);

// var slope = (double)pt.Y / (double)pt.X;
// Console.WriteLine($"A line from the origin to the point {pt} has a slope of {slope}.");

// pt.X = pt.X + 5;
// Console.WriteLine($"The point is now at {pt}.");

// var pt2 = pt with { Y = 10 };
// Console.WriteLine($"The new point is at {pt2}.");

// var subscript = (A: 0, B: 0);
// subscript = pt2;
// Console.WriteLine(subscript);

// var namedData = (Name: "Morning observation", Temp: 17, Wind: 4);
// var person = (FirstName: "", LastName: "");
// var order = (Product: "guitar picks", style: "triangle", quantity: 500, UnitPrice: 0.10m);

// Console.WriteLine($"Order total: {order.quantity * order.UnitPrice:C2}");

// using System;
// public record Internship(string CompanyName, string City, int MonthsDuration)
// {
//     public bool isLongTerm() => MonthsDuration >= 6;
// }

// class Program
// {
//     static void Main()
//     {
//         Internship myInternship = new Internship("Tkxel", "Bahawalpur", 6);
//         Console.WriteLine($"Company: {myInternship.CompanyName}");
//         Console.WriteLine($"City: {myInternship.City}");
//         Console.WriteLine($"Duration (months): {myInternship.MonthsDuration}");

//         Console.WriteLine($"Is long term internship: {myInternship.isLongTerm()}");
//     }
// }

using System;

public record Inverter(string Model, double InputVoltage, double OutputVoltage)
{
    public double GetEfficiency()
    {
        return (OutputVoltage / InputVoltage) * 100;
    }
}

class Program
{
    public static void Main()
    {
        Inverter myInverter = new Inverter("SolarMax 5k", 400.0, 380.0);
        Inverter updatedInverter = myInverter with {OutputVoltage = 390.0};

        Console.WriteLine($"The Efficency of Inverter is: {updatedInverter.GetEfficiency()}");
    }
}
