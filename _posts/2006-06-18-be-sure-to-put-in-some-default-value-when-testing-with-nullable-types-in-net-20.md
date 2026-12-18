---
layout: post
title: "Be sure to put in some default value when testing with Nullable types in .NET 2.0"
date: 2006-06-18T05:01:24.817000-07:00
tags: [".NET 2.0"]
author: "adminKris"
guid: "4bb89885-d3bb-4a00-94c6-be3b1a343078"
redirect_from:
  - /PermaLink,guid,4bb89885-d3bb-4a00-94c6-be3b1a343078.aspx/
  - /CommentView,guid,4bb89885-d3bb-4a00-94c6-be3b1a343078.aspx/
  - /BeSureToPutInSomeDefaultValueWhenTestingWithNullableTypesInNET20.aspx/
  - /2006/06/18/BeSureToPutInSomeDefaultValueWhenTestingWithNullableTypesInNET20.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-07-12T13:23:12.687500-07:00
---

Nullable types in .NET 2.0 are a great asset for many developers. I use them all the time in my current project. However there are some things that you should be aware of. Because they can be filled in or can be null you should perform some extra checks in order to get your code to behave like you would expect it.

I've written some sample code that uses a nullable DateTime *endDate.* In applications this can be used to denote a period, startDate - endDate with the endDate being as such that it will never expire. In .NET 1.x we would've just filled it up with new DateTime(9999, 12, 31);. With nullable types you can just let it be null and check appropriately.

```html
<%@ Page Language="C#"%>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

   protected void Page_Load(object sender, EventArgs e)
   {
       DateTime startDate = newDateTime(2004, 5, 23);

       // Using a nullable DateTime can represent an occurance that doesn't expire.
       // In a database, like SQL Server, you can have this field set to NULL.
       DateTime? endDate = null;
       DateTime toCheck = newDateTime(2006, 6, 13);

       // First example: this test will fail because we check
       // a normal DateTime against a nullable DateTime without
       // replacing it with something to check against when it's null.
       // Note however that this code compiles! It's only not working out
       // in a functional logic way because it doesn't do what we would expect.
       if (startDate <= toCheck && toCheck < endDate)
           LabelEndDateNull.Text = true.ToString();
       else
           LabelEndDateNull.Text = false.ToString();


       // Second example: now we're checking, and replacing it with an appropriate
       // value in case it's null, so the test will pass as expected.
       // The trick here is to use the GetValueOrDefault() method on a Nullable type
       // to replace it with a default value in case it's null.
       if (startDate <= toCheck && toCheck < endDate.GetValueOrDefault(DateTime.MaxValue))
           LabelEndDateNullButWithGetValueOrDefaultUsage.Text = true.ToString();
       else
           LabelEndDateNullButWithGetValueOrDefaultUsage.Text = false.ToString();

       // Third example: this one's exactly the same as the previous, second, example.
       // Only here I'm applying the great ?? operator available in C# 2.0.
       if (startDate <= toCheck && toCheck < (endDate ?? DateTime.MaxValue))
           LabelEndDateNullButWithCheck.Text = true.ToString();
       else
           LabelEndDateNullButWithCheck.Text = false.ToString();


       // Fourth example: fill up the nullable DateTime with some actual value:
       endDate = newDateTime(2007, 1, 1);

       // We can see, this is easier when done debugging the code, that the enddate
       // now has some actual value and the test will pass.
       if (startDate <= toCheck && toCheck < (endDate ?? DateTime.MaxValue))
           LabelEndDateNotNull.Text = true.ToString();
       else
           LabelEndDateNotNull.Text = false.ToString();
   }

</script>

<html xmlns="http://www.w3.org/1999/xhtml">
<head runat="server">
   <title>Untitled Page</title>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       Enddate = null:
       <asp:Label ID="LabelEndDateNull" runat="server"></asp:Label>
       <br/>
       <br/>
       Enddate = null but with GetValueOrDefault method:
       <asp:Label ID="LabelEndDateNullButWithGetValueOrDefaultUsage" runat="server"></asp:Label>
       <br/>
       <br/>
       Enddate = null but with ?? check:
       <asp:Label ID="LabelEndDateNullButWithCheck" runat="server"></asp:Label><br/>
       <br/>
       EndDate != null:
       <asp:Label ID="LabelEndDateNotNull" runat="server"></asp:Label></div>
   </form>
</body>
</html>
```

The output of this little code sample is:

Enddate = null: False 
 
Enddate = null but with GetValueOrDefault method: True 
 
Enddate = null but with ?? check: True 
 
EndDate != null: True

Take a look at the comment in the code, or better yet: debug it on your own dev machine, to see the subtle difference between the first and second example. The third example's just the same as the second but uses the ?? operator, the one that I prefer in my code because its shorter. [The ?? operator, or null coalescing operator, is only available in C# 2.0](http://msdn2.microsoft.com/en-us/library/2hxce09y.aspx "Operators Compared in Different Languages").

Grz, Kris.

[![kick it on DotNetKicks.com](http://www.dotnetkicks.com/Services/Images/KickItImageGenerator.ashx?url=http://blog.krisvandermast.com/BeSureToPutInSomeDefaultValueWhenTestingWithNullableTypesInNET20.aspx)](http://www.dotnetkicks.com/kick/?url=http://blog.krisvandermast.com/BeSureToPutInSomeDefaultValueWhenTestingWithNullableTypesInNET20.aspx)
