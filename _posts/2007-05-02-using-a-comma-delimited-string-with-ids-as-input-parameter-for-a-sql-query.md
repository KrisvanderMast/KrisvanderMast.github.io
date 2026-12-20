---
layout: post
title: "Using a comma delimited string with id's as input parameter for a SQL query"
date: 2007-05-02T11:06:40.211000-07:00
tags: ["ASP.NET", "SQL Server", "Grid controls", "T-SQL"]
author: "adminKris"
guid: "2a15f9d4-dd4d-4a98-b63e-10aa5241b83f"
redirect_from:
  - /PermaLink,guid,2a15f9d4-dd4d-4a98-b63e-10aa5241b83f.aspx/
  - /CommentView,guid,2a15f9d4-dd4d-4a98-b63e-10aa5241b83f.aspx/
  - /UsingACommaDelimitedStringWithIdsAsInputParameterForASQLQuery.aspx/
  - /2007/05/02/UsingACommaDelimitedStringWithIdsAsInputParameterForASQLQuery.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2007-05-02T11:29:43.758625-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

I just recently found out about a custom Split function for SQL Server 2000/2005 while I was reading this article: [Designing Reports with SQL Server Reporting Services 2005](http://msdn.microsoft.com/msdnmag/issues/06/06/DataPoints/default.aspx "Reporting Services"). It mentioned a custom Split function made in T-SQL that could take in a delimited string with id's.

Today I had the need of such a functionality in my current project and luckely remembered where I saw it in the first place. Since I like it I thought I would create a small example for it. What it does is retrieve, from the Northwind database, some data of the Employees table and binds it to a GridView control. If you check several checkboxes and press the button you get, for those selected emloyees, to see everything that's in the database for them.

[Grab the Split function](http://msdn.microsoft.com/msdnmag/code/Default.aspx?level=root&file=procs.sql&url=http%3a%2f%2fmsdn.microsoft.com%2fmsdnmag%2fissues%2f06%2f06%2fDataPoints%2fdefault.aspx) from the article or get it here:

```sql
IF EXISTS (
  SELECT *
    FROM INFORMATION_SCHEMA.ROUTINES
   WHERE SPECIFIC_NAME = N'Split'
)
   DROP FUNCTION Split
GO
CREATE FUNCTION dbo.Split
(
    @ItemList NVARCHAR(4000),
    @delimiter CHAR(1)
)
RETURNS @IDTable TABLE (Item VARCHAR(50))
AS

BEGIN
    DECLARE @tempItemList NVARCHAR(4000)
    SET @tempItemList = @ItemList

    DECLARE @i INT
    DECLARE @Item NVARCHAR(4000)

    SET @tempItemList = REPLACE (@tempItemList, ' ', '')
    SET @i = CHARINDEX(@delimiter, @tempItemList)

    WHILE (LEN(@tempItemList) > 0)
    BEGIN
        IF @i = 0
            SET @Item = @tempItemList
        ELSE
            SET @Item = LEFT(@tempItemList, @i - 1)
        INSERT INTO @IDTable(Item) VALUES(@Item)
        IF @i = 0
            SET @tempItemList = ''
        ELSE
            SET @tempItemList = RIGHT(@tempItemList, LEN(@tempItemList) - @i)
        SET @i = CHARINDEX(@delimiter, @tempItemList)
    END
    RETURN
END
GO
```

*All credits go the respective author of the formentioned article for making the function*.

I created the following stored procedure that makes use of the Split function:

```sql
CREATE PROCEDURE USP_RetrieveInformationForSelectedEmployees
    @p_selectedEmployees    NVARCHAR(50)
AS
BEGIN
    SELECT *
    FROM Employees
    WHERE EmployeeID in (SELECT Item FROM split(@p_selectedEmployees, ','))
END
```

And this is the ASP.NET webform:

```html
<%@ Page Language="C#" %>
<%@ Import Namespace="System.Data.SqlClient" %>
<%@ Import Namespace="System.Web.Configuration" %>
<%@ Import Namespace="System.Data" %>

<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN"
    "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">

<script runat="server">

    protected void Button1_Click(object sender, EventArgs e)
    {
        RetrieveInformationForSelectedEmployees();
    }

    private void RetrieveInformationForSelectedEmployees()
    {
        StringBuilder sb = new StringBuilder();

        // First loop through the GridView and see which
        // employees were selected. I use the StringBuilder
        // since the list could be a very long list.
        foreach (GridViewRow row in GridView1.Rows)
        {
            if (((CheckBox)row.FindControl("CheckBox1")).Checked)
            {
                sb.Append(GridView1.DataKeys[row.RowIndex].Value.ToString() + ',');
            }
        }

        using (SqlConnection conn = new SqlConnection(WebConfigurationManager.ConnectionStrings
            ["NorthwindConnectionString"].ConnectionString))
        {
            using (SqlCommand cmd = new SqlCommand("USP_RetrieveInformationForSelectedEmployees", conn))
            {
                cmd.CommandType = CommandType.StoredProcedure;
                cmd.Parameters.AddWithValue("@p_selectedEmployees", sb.ToString());

                DataSet ds = new DataSet();
                SqlDataAdapter da = new SqlDataAdapter(cmd);
                da.Fill(ds);

                GridViewResult.DataSource = ds;
                GridViewResult.DataBind();
            }
        }
    }

</script>

<html xmlns="http://www.w3.org/1999/xhtml" >
<head runat="server">
    <title>Untitled Page</title>
</head>
<body>
    <form id="form1" runat="server">
    <div>
        <asp:GridView ID="GridView1" runat="server" AutoGenerateColumns="False"
            DataKeyNames="EmployeeID" DataSourceID="SqlDataSource1">
            <Columns>
                <asp:TemplateField>
                    <ItemTemplate>
                        <asp:CheckBox ID="CheckBox1" runat="server" />
                    </ItemTemplate>
                </asp:TemplateField>
                <asp:BoundField DataField="LastName" HeaderText="LastName"
                    SortExpression="LastName" />
                <asp:BoundField DataField="FirstName" HeaderText="FirstName"
                    SortExpression="FirstName" />
                <asp:BoundField DataField="Title" HeaderText="Title"
                    SortExpression="Title" />
            </Columns>
        </asp:GridView>
        <asp:SqlDataSource ID="SqlDataSource1" runat="server"
            ConnectionString="<%$ ConnectionStrings:NorthwindConnectionString %>"
            SelectCommand="SELECT [EmployeeID], [LastName], [FirstName], [Title]
            FROM [Employees] ORDER BY [LastName], [FirstName]">
        </asp:SqlDataSource>

        <asp:Button ID="Button1" runat="server" Text="Retrieve data" OnClick="Button1_Click" />
        <p>
            <asp:GridView runat="server" ID="GridViewResult" />
        </p>
    </div>
    </form>
</body>
</html>
```




In lines 23 upto 29 I loop over the rows in the GridView and see if the checkbox in the first column was checked. If it was, I append the DataKey value of it to the StringBuilder instance. On line 37 I pass the string of all the selected employee IDs. The stored procedure uses the Split function in the IN clause.

Have fun!

Grz, Kris.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (4)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong><a href="http://proxy.flyy.info" rel="nofollow ugc noopener">Mao</a></strong> &middot; <time>May 04, 2007</time></p>
<p>Thanks for your share.<br>
It's very very useful for me.</p>
</blockquote>

<blockquote>
<p><strong><a href="http://blog.josh420.com" rel="nofollow ugc noopener">Josh Stodola</a></strong> &middot; <time>May 17, 2007</time></p>
<p>Thats an interesting approach, Kris.  That can be used in several various scenarios.<br>
<br>
Thanks alot for sharing!!</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>May 17, 2007</time></p>
<p>I used this technique on several occasions in my former project. I didn't want to hit the database multiple times for each line in the checkboxlist and went for this approach. It worked like a charm.</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>May 18, 2007</time></p>
<p>I just found out about this article: <a href="http://weblogs.asp.net/jgalloway/archive/2007/02/16/passing-lists-to-sql-server-2005-with-xml-parameters.aspx" rel="nofollow ugc noopener">Passing lists to SQL Server 2005 with XML Parameters<br>
</a>.<br>
<br>
Grz, Kris.</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
