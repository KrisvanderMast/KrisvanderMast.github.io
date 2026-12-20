---
layout: post
title: "Adding a dynamic control to a placeholder control and wire up the event."
date: 2006-06-25T06:13:21.575250-07:00
tags: ["ASP.NET", "VB.NET"]
author: "adminKris"
guid: "3a2c3a5f-933a-4d03-8ed6-44ca25f3afa5"
redirect_from:
  - /PermaLink,guid,3a2c3a5f-933a-4d03-8ed6-44ca25f3afa5.aspx/
  - /CommentView,guid,3a2c3a5f-933a-4d03-8ed6-44ca25f3afa5.aspx/
  - /AddingADynamicControlToAPlaceholderControlAndWireUpTheEvent.aspx/
  - /2006/06/25/AddingADynamicControlToAPlaceholderControlAndWireUpTheEvent.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-06-25T06:13:21.575250-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

Most controls are just drag & dropped on a webform or handcoded by a developer in the source view of the document. Although these controls can display dynamic data, for example coming from a database, the controls on the webform themselves remain static. In some scenario's however you want dynamically added controls. For example if a certain authenticated user views the page you want to show more information, or depending on a certain choice you want to load a Repeater control with data or a DateTime control. In this article I instantiate a RadioButtonList control, add it to a PlaceHolder control and wire up the SelectedIndexChanged event of the RadioButtonList instance. Listing 1 shows the C# version and Listing 2 the VB.NET version. Either version is equivalent and it's quite easy to compare both of the code snippets since both have the same equivalent code on the same line.

Listing 1: C# version:

```html
<%@ Page Language="C#" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">
   protected override void OnInit(EventArgs e)
   {
       base.OnInit(e);

       // Instantiate a RadioButtonList control
       RadioButtonList rbl = new RadioButtonList();

       rbl.AutoPostBack = true;
       rbl.ID = "rblID";

       // Wire up the eventhandler
       rbl.SelectedIndexChanged += new EventHandler(rbl_SelectedIndexChanged);

       // Add the items
       rbl.Items.Add(new ListItem("One", "1"));
       rbl.Items.Add(new ListItem("Two", "2"));
       rbl.Items.Add(new ListItem("Three", "3"));

       rbl.DataBind();

       PlaceHolder1.Controls.Add(rbl);
   }

   void rbl_SelectedIndexChanged(object sender, EventArgs e)
   {
       // Get the control and cast it to the
       // appropriate type. In our case a RadioButtonList.
       RadioButtonList c = (RadioButtonList)FindControl("rblID");
       Label1.Text = c.SelectedItem.Text;
   }
</script>

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
   <title>Untitled Page</title>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       <asp:PlaceHolder ID="PlaceHolder1" runat="server" /><br />
       <asp:Label runat="server" ID="Label1" />
   </div>
   </form>
</body>
</html>
```

Listing 2: VB.NET version:

```html
<%@ Page Language="VB" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

   Protected Sub Page_Init(ByVal sender As Object, ByVal e As System.EventArgs)


       ' Instantiate a RadioButtonList control
       Dim rbl As New RadioButtonList

       rbl.AutoPostBack = True
       rbl.ID = "rblID"

       ' Wire up the event handler
       AddHandler rbl.SelectedIndexChanged, AddressOf rbl_SelectedIndexChanged

       ' Add the items
       rbl.Items.Add(New ListItem("One", "1"))
       rbl.Items.Add(New ListItem("Two", "2"))
       rbl.Items.Add(New ListItem("Three", "3"))

       rbl.DataBind()

       PlaceHolder1.Controls.Add(rbl)

   End Sub

   Protected Sub rbl_SelectedIndexChanged(ByVal sender As Object, ByVal e As EventArgs)

       ' Get the control and cast it to the
       ' appropriate type. In our case a RadioButtonList.
       Dim c As RadioButtonList = DirectCast(FindControl("rblID"), RadioButtonList)
       Label1.Text = c.SelectedItem.Text

   End Sub

</script>

<html xmlns="http://www.w3.org/1999/xhtml">
<head runat="server">
   <title>Untitled Page</title>
</head>
<body>
   <form id="form1" runat="server">
       <div>
           <asp:PlaceHolder ID="PlaceHolder1" runat="server" /><br />
           <asp:Label runat="server" ID="Label1" />
       </div>
   </form>
</body>
</html>
```

On line 11 the RadioButtonList is instantiated. After that it's given an ID and the AutoPostBack property is set to true (line numbers 13 & 14). 
Then we wire up the event that'll be handled when a certain selection is made, remember we set the AutoPostBack property to true so once another choice than the current is made an automatic postback to the server will occur. Note the different syntax for C# and VB.NET to wire event handlers on line 17.

At this moment we already have a RadioButtonList instance, wired up the SelectedIndexChanged event, added 3 items to it and databound these items (Lines 20 to 24) but at this moment it's still not visible to the enduser since it was not already put on the page. ASP.NET provides a dedicated control for this: the PlaceHolder control. You can place this control somewhere on your webform and later on use it to hang dynamic controls to. Another convenient control for this is the Panel control. Adding our RadioButtonList to the PlaceHolder control is done on line 26.

We can now render our webform in a browser and upon checking a radiobutton in the list an automatic postback occurs, goes through the code of adding the RadioButtonList again to the page in the Page\_Init/OnInit event again, which is necessary because the page has completely forgotten about the existance of it after the previous rendering. After that the rbl\_SelectedIndexChanged event gets handled. 
In this event we first need to obtain the correct control based upon its ID property with the FindControl method. This method returns an instance of a Control class, which is the base class of all controls in ASP.NET. Once obtained we need to cast it back to the proper class, which is in this case a RadioButtonList. Once cast the Text property of the SelectedItem is used to fill up the Text property of the Label control.

Grz, Kris.
