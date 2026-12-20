---
layout: post
title: "Setting the Width of a Control"
date: 2006-10-23T03:05:53.560000-07:00
tags: ["ASP.NET", "Tutorial", "Controls"]
author: "adminKris"
guid: "835b0dfe-7ea2-4228-a4ce-baeeb9cc45c3"
redirect_from:
  - /PermaLink,guid,835b0dfe-7ea2-4228-a4ce-baeeb9cc45c3.aspx/
  - /CommentView,guid,835b0dfe-7ea2-4228-a4ce-baeeb9cc45c3.aspx/
  - /SettingTheWidthOfAControl.aspx/
  - /2006/10/23/SettingTheWidthOfAControl.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-10-23T03:07:29.997625-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

Setting the Width property of a control in ASP.NET is mostly done in the properties pane or by declaratively setting it in the markup. However sometimes you want to set it in code. This can be done by using the [Unit structure](http://msdn2.microsoft.com/en-us/library/system.web.ui.webcontrols.unit.aspx "Unit structure").

I crafted some small example that you can run to play around with the different UnitType enumerations. Possible choises are:

**Cm** Measurement is in centimeters. 
**Em** Measurement is relative to the height of the parent element's font. 
**Ex** Measurement is relative to the height of the lowercase letter x of the parent element's font. 
**Inch** Measurement is in inches. 
**Mm** Measurement is in millimeters. 
**Percentage** Measurement is a percentage relative to the parent element. 
**Pica** Measurement is in picas. A pica represents 12 points. 
**Pixel** Measurement is in pixels. 
**Point** Measurement is in points. A point represents 1/72 of an inch.

The sample provided here loops over the possible unit types and fills up the dropdownlist. The second textbox is used to fill in an amount to set the Width of the first textbox control to. If you don't fill in an amount it automatically defaults to 30.

```html
<%@ Page Language="C#" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

   protected void Page_Load(object sender, EventArgs e)
   {
       if (!Page.IsPostBack)
       {
           // Set the original width to 300 pixels
           TextBox1.Width = new Unit(300);

           // Loop over the possible unit types
           foreach (string s in Enum.GetNames(typeof(UnitType)))
               DropDownListSelectUnitType.Items.Add(Enum.Format(typeof(UnitType), Enum.Parse(typeof(UnitType), s), "G"));
       }
   }

   protected void Button1_Click(object sender, EventArgs e)
   {
       // Obtain the chosen width, if it's not filled it default to 30
       int width = !String.IsNullOrEmpty(TextBoxSetWidth.Text) ? Convert.ToInt32(TextBoxSetWidth.Text) : 30;

       // Obtain the chosen unit type
       UnitType type = (UnitType)Enum.Parse(typeof(UnitType), DropDownListSelectUnitType.SelectedItem.Text, true);

       // Use the Unit structure to set the width of the textbox
       TextBox1.Width = new Unit(width, type);
   }
</script>

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
   <title>Untitled Page</title>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       <asp:TextBox ID="TextBox1" runat="server"></asp:TextBox><br />
       <br />
       <br />
       Width: <asp:TextBox ID="TextBoxSetWidth" runat="server" Width="40px"></asp:TextBox><br />
       Type: <asp:DropDownList ID="DropDownListSelectUnitType" runat="server">
       </asp:DropDownList><br />
       <asp:Button ID="Button1" runat="server" Text="Set Textboxes width" OnClick="Button1_Click" />
   </div>
   </form>
</body>
</html>
```

Grz, Kris.
