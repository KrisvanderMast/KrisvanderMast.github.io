---
layout: post
title: "Just installed the update of Webmatrix 2 beta"
date: 2012-03-05T16:01:53.625984-05:00
tags: ["Webmatrix"]
author: "adminKris"
guid: "4efd9d55-2da4-45b0-a860-d45e04ad8f32"
redirect_from:
  - /PermaLink,guid,4efd9d55-2da4-45b0-a860-d45e04ad8f32.aspx/
  - /CommentView,guid,4efd9d55-2da4-45b0-a860-d45e04ad8f32.aspx/
  - /JustInstalledTheUpdateOfWebmatrix2Beta.aspx/
  - /2012/03/05/JustInstalledTheUpdateOfWebmatrix2Beta.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2012-03-05T16:01:53.625984-05:00
image:
  path: /images/posts/2012-03-05-just-installed-the-update-of-webmatrix-2-beta.png
  alt: "Just installed the update of Webmatrix 2 beta"
---

Just as of today there’s a new update of [WebMatrix 2 Beta for download](http://www.microsoft.com/web/webmatrix/betafeatures.aspx "WebMatrix 2 Beta for download"). One of the direct changes that one can see is that WebPages 2 coolness dripped into it too.

For example, in the past one had to write:

```xml
<a class="order-button" href="@Href("~/order", featured.Id)" title="Order @featured.Name">Order Now</a>
```

And now that has become:

```xml
<a class="order-button" href="~/order/@featured.Id" title="Order @featured.Name">Order Now</a>
```

Notice the difference? Cool huh? And WebPages 2 holds more nifty cool features that will help out web developers all around the globe.

I’m looking forward to see this small yet powerful tool come to a final release. Hopefully soon.

Grz, Kris.
