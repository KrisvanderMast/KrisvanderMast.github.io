---
layout: post
title: "Setting properties on a User Control declaratively"
date: 2006-07-21T11:39:14.865000-07:00
tags: ["ASP.NET", "Tutorial", "User Controls"]
author: "adminKris"
guid: "783e984c-f19b-45f1-975a-6230dfce1458"
redirect_from:
  - /PermaLink,guid,783e984c-f19b-45f1-975a-6230dfce1458.aspx/
  - /CommentView,guid,783e984c-f19b-45f1-975a-6230dfce1458.aspx/
  - /SettingPropertiesOnAUserControlDeclaratively.aspx/
  - /2006/07/21/SettingPropertiesOnAUserControlDeclaratively.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-10-23T07:50:32.403875-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

Most people that have even limited experience with ASP.NET know that you can set the properties of a server control quite easily in the Properties pane of vs.net. Once done this gets set declaratively in the attributes collection of the control. You can see this quite easily when you take a look at the markup of your webform.

A little less known however is the fact that this also can be done with user controls. You can create a public property on the user control, place it on a webform and set, declaratively, the property in the markup of your webform. 
I did it myself a couple of years ago when I crafted a user control that on a certain webform would show the entire list coming from a database and on another webform it should only let a subset of that list be seen. So using this technique I was able to set which list would be shown, from the webform. Keeping the webform in control of what's shown once it was rendered.

A small example is in place here:

First I have my user control:

```html
<%@ Control Language="C#" ClassName="PropertySetDeclaratively" %>

<script runat="server">

   public string ShowValue
   {
       set { Label1.Text = value; }
   }

</script>

<asp:Label ID="Label1" runat="server" Text="Label"></asp:Label>
```

As you can see, I created a public property ShowValue in which the Text of the Label control, Label1, will be set to the value that's passed to it.

And the webform which hosts the user control:

```html
<%@ Page Language="C#" %>

<%@ Register Src="PropertySetDeclaratively.ascx" TagName="PropertySetDeclaratively"
   TagPrefix="uc1" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN"
   "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

</script>

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
   <title>Untitled Page</title>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       <uc1:PropertySetDeclaratively ID="PropertySetDeclaratively1" runat="server" ShowValue="13" />
   </div>
   </form>
</body>
</html>
```

In the syntax on line 20 you see that the ShowValue, the public property on the user control, is set to 13. Once rendered the Label will be filled up with the passed content. Also be aware that the declaratively set property is filled up even before the OnInit event of the user control gets handled.

As a nice side effect we can also turn off ViewState for the Label control because it gets set automatically on each page call, be it either an initial request or a postback. You turn of Viewstate of a control by setting its EnableViewState property to false.

Grz, Kris.
