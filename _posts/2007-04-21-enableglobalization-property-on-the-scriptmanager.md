---
layout: post
title: "EnableGlobalization property on the ScriptManager"
date: 2007-04-21T08:29:30.774000-07:00
tags: ["ASP.NET|ASP.NET AJAX"]
author: "adminKris"
guid: "d5cb0d97-2563-46f5-b976-7f2cb7f45905"
redirect_from:
  - /PermaLink,guid,d5cb0d97-2563-46f5-b976-7f2cb7f45905.aspx/
  - /CommentView,guid,d5cb0d97-2563-46f5-b976-7f2cb7f45905.aspx/
  - /EnableGlobalizationPropertyOnTheScriptManager.aspx/
  - /2007/04/21/EnableGlobalizationPropertyOnTheScriptManager.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2007-04-30T15:32:57.977375-07:00
---

Last week I needed a calendar control to input dates into a textbox, in Belgian notation, so I decided to give the Calendar extender control in the ASP.NET AJAX Toolkit a go.

I put this line in my web.config: <globalization culture="nl-BE" uiCulture="nl-BE" />

I added a TextBox control and a Calendar extender but it always gave me US notation. So I went out looking for a solution. Searching on the ASP.NET forums quickly answered my question. The ScriptManagers EnableGlobalization property seems not to be set by default. After setting it to true my problem was solved immediately.

This was my little test code:

```html
<%@ Page Language="C#" AutoEventWireup="true" CodeFile="culturewithoutsettingscriptmanager.aspx.cs" Inherits="culturewithoutsettingscriptmanager" %>
<%@ Register Assembly="AjaxControlToolkit" Namespace="AjaxControlToolkit" TagPrefix="ajaxToolkit" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
   <title>Untitled Page</title>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       <asp:ScriptManager ID="ScriptManager1" runat="server" EnableScriptGlobalization="true">
       </asp:ScriptManager>
       <asp:TextBox runat="server" ID="TextBoxDate" Width="116px" />
       <asp:Button runat="server" ID="ButtonSave" OnClick="ButtonSave_Click" Text="Save" />
       <br />
       <asp:Label ID="LabelDate" runat="server"></asp:Label>
       <ajaxToolkit:CalendarExtender runat="server" ID="Calendar1"
       FirstDayOfWeek="Monday"
       TargetControlID="TextBoxDate" />
   </div>
   </form>
</body>
</html>
```

And the CodeFile:

```csharp
using System;
using System.Data;
using System.Configuration;
using System.Collections;
using System.Web;
using System.Web.Security;
using System.Web.UI;
using System.Web.UI.WebControls;
using System.Web.UI.WebControls.WebParts;
using System.Web.UI.HtmlControls;

public partial class culturewithoutsettingscriptmanager : System.Web.UI.Page
{
   protected void Page_Load(object sender, EventArgs e)
   {

   }
   protected void ButtonSave_Click(object sender, EventArgs e)
   {
       DateTime dt;
       DateTime.TryParse(TextBoxDate.Text.Trim(), out dt);

       LabelDate.Text = dt.ToShortDateString();
   }
}
```

Testing it with my birthdate, 13/06/1975, I got the expected result in LabelDate.

Grz, Kris.

[![kick it on DotNetKicks.com](http://www.dotnetkicks.com/Services/Images/KickItImageGenerator.ashx?url=http://blog.krisvandermast.com/EnableGlobalizationPropertyOnTheScriptManager.aspx)](http://www.dotnetkicks.com/kick/?url=http://blog.krisvandermast.com/EnableGlobalizationPropertyOnTheScriptManager.aspx)
