---
layout: post
title: "ASP.NET 2.0 page life cycle"
date: 2006-07-10T10:48:47.468000-07:00
tags: ["ASP.NET", ".NET 2.0", "Page Life Cycle"]
author: "adminKris"
guid: "bbeb853d-16be-4db2-8917-3b2cf4cf42b8"
redirect_from:
  - /PermaLink,guid,bbeb853d-16be-4db2-8917-3b2cf4cf42b8.aspx/
  - /CommentView,guid,bbeb853d-16be-4db2-8917-3b2cf4cf42b8.aspx/
  - /ASPNET20PageLifeCycle.aspx/
  - /2006/07/10/ASPNET20PageLifeCycle.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-07-10T13:07:48.125000-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

When ASP.NET 2.0 was still out of reach for most people I already found on the internet a great looking diagram I downloaded in the past. All credits go to the original designer of the diagram: **Léon Andrianarivony**. Because I couldn't find the original blogpost anymore I decided to share it with you, the readers of this blog. Enjoy!

[![](/images/ASP.NET-2.0-life-cycle_th.png)](/images/ASP.NET-2.0-life-cycle.png)

Grz, Kris.

<!-- dasblog-comments:start -->

---

## Comments from the old blog (2)

{% raw %}
<p class="notice--info">These comments were posted on the original dasBlog version of this blog and are kept here for reference.</p>

<blockquote>
<p><strong>Morok</strong> &middot; <time>July 21, 2006</time></p>
<p>And where is "page unload" event?</p>
</blockquote>

<blockquote>
<p><strong><a href="http://www.krisvandermast.com/" rel="nofollow ugc noopener">Kris van der Mast</a></strong> &middot; <time>July 21, 2006</time></p>
<p>Hmm, it seems you're absolutely right. I guess Léon left it out for some reason. Normally it should come after the Render event and behind the Unload the Dispose event kicks in. Actually this was the case in 1.x. It could be that there are still some other events kicking in between the Render and Unload event.<br>
<br>
Grz, Kris.</p>
</blockquote>

{% endraw %}
<!-- dasblog-comments:end -->
