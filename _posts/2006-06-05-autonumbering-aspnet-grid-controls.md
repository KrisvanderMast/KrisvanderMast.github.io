---
layout: post
title: "Autonumbering ASP.NET grid controls."
date: 2006-06-05T07:27:28.180000-07:00
tags: ["ASP.NET", "ASP.NET|Grid controls", "Tutorial"]
author: "adminKris"
guid: "62b400cf-78f7-40f0-8399-83e21e2a5b23"
redirect_from:
  - /PermaLink,guid,62b400cf-78f7-40f0-8399-83e21e2a5b23.aspx/
  - /CommentView,guid,62b400cf-78f7-40f0-8399-83e21e2a5b23.aspx/
  - /AutonumberingASPNETGridControls.aspx/
  - /2006/06/05/AutonumberingASPNETGridControls.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-10-23T03:08:21.341375-07:00
---

I read this kind of questions multiple times on the $blank(forums.asp.net,ASP.NET forums). Most of the time it's suggested that one can use one of the events of the grid control they're using to use the FindControl method to find a Label control in one of the template columns and add the current row number to its Text property. I also used to do it like that when I started with ASP.NET.

However it can be done easier, and in markup, without the use of events, and best of all, the grid controls(1) of ASP.NET support the technique.

![](/images/autonumber_grid_controls.png) 
**Figure 1**: The GridView, DataGrid, Repeater and DataList controls shown to present the technique.

If Figure 1 you can see that it also supports pagination, which is shown in the GridView control.

Code says more than words so here goes:

```html
<%@ Page Language="C#" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

   protected void DataGrid1_PageIndexChanged(object source, DataGridPageChangedEventArgs e)
   {
       DataGrid1.CurrentPageIndex = e.NewPageIndex;
       DataGrid1.DataBind();
   }
</script>

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
   <title>Autonumbering grid controls</title>
</head>
<body>
   <form id="form1" runat="server">
   <div>
       GridView</div>
       <asp:GridView ID="GridView1" runat="server" AllowPaging="True" AllowSorting="True"
           AutoGenerateColumns="False" DataSourceID="SqlDataSource1" PageSize="5">
           <Columns>
           <asp:TemplateField>
               <ItemTemplate>
                   <%# Container.DataItemIndex + 1 %>
               </ItemTemplate>
           </asp:TemplateField>
               <asp:BoundField DataField="CategoryName" HeaderText="CategoryName" SortExpression="CategoryName" />
               <asp:BoundField DataField="Description" HeaderText="Description" SortExpression="Description" />
           </Columns>
       </asp:GridView>
       <br />
       DataGrid
       <br />
       <asp:DataGrid runat="server" ID="DataGrid1" DataSourceID="SqlDataSource1" AllowPaging="True" OnPageIndexChanged="DataGrid1_PageIndexChanged" PageSize="5">
           <Columns>
               <asp:TemplateColumn>
                   <ItemTemplate>
                       <%# Container.DataSetIndex + 1 %>
                   </ItemTemplate>
               </asp:TemplateColumn>
           </Columns>
       </asp:DataGrid><br />
       Repeater<br />
       <asp:Repeater ID="Repeater1" runat="server" DataSourceID="SqlDataSource1">
           <ItemTemplate>
               <span style="margin-right:20px;"><%# Container.ItemIndex + 1 %></span>
               <span><%# Eval("CategoryName") %> <%# Eval("Description") %></span><br />
           </ItemTemplate>
       </asp:Repeater><br />
       DataList
       <br />
       <asp:DataList ID="DataList1" runat="server" DataSourceID="SqlDataSource1">
           <ItemTemplate>
               <%# Container.ItemIndex + 1 %>
               CategoryName:
               <asp:Label ID="CategoryNameLabel" runat="server" Text='<%# Eval("CategoryName") %>'>
               </asp:Label><br />
               Description:
               <asp:Label ID="DescriptionLabel" runat="server" Text='<%# Eval("Description") %>'>
               </asp:Label><br />
               <br />
           </ItemTemplate>
       </asp:DataList>
       <asp:SqlDataSource ID="SqlDataSource1" runat="server" ConnectionString="<%$ ConnectionStrings:NorthwindConnectionString %>"
           SelectCommand="SELECT [CategoryName], [Description] FROM [Categories]"></asp:SqlDataSource>
   </form>
</body>
</html>
```

For simplicity I used the SqlDataSource control that ships with ASP.NET 2.0 and used the Northwind database (lines 67 - 68). The following lines are of importance: **27**, **41**, **49** and **57**. The + 1 is added each time because of the zero based index.

As you can see, it's each time a very simple addition to the markup of the grid control you're using but it adds that nice extra touch of information that endusers like to see.

Grz, Kris.

(1): I tested it upon the GridView, DataGrid, DataList and Repeater controls.

[![kick it on DotNetKicks.com](http://www.dotnetkicks.com/Services/Images/KickItImageGenerator.ashx?url=http://blog.krisvandermast.com/AutonumberingASPNETGridControls.aspx)](http://www.dotnetkicks.com/kick/?url=http://blog.krisvandermast.com/AutonumberingASPNETGridControls.aspx)

<!-- dasblog-comments:start -->

---

## Comments from the old blog (2)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://www.soetamrizky.net" rel="nofollow ugc noopener">Soetam Rizky</a></strong> &middot; <time>June 29, 2006</time></p>
<p>Great, simple but ( once again ) great example for a newbie like me.<br>
thx.</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>June 30, 2006</time></p>
<p>Yep, that's what I'm doing it for. Glad you liked the article.<br>
<br>
Grz, Kris.</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
