---
layout: home
permalink: /
title: "Dr. Joshua Holstein"
excerpt: "Postdoctoral Researcher & Research Lab Lead in Human-AI Collaboration at Karlsruhe Institute of Technology (KIT)."
redirect_from:
  - /about/
  - /about.html
---

{% include base_path %}

<section class="hero" aria-labelledby="hero-name">
  <div class="hero__intro">
    <p class="eyebrow">Postdoctoral Researcher &amp; Lab Lead &middot; KIT</p>
    <h1 id="hero-name" class="hero__title">Dr. Joshua Holstein</h1>
    <p class="hero__lead">
      I study how to design human&ndash;AI collaboration systems where people know when to rely on AI, have reason to contribute their judgment, and retain the expertise to do so.
    </p>
    <p class="hero__bio">
      I am a postdoctoral researcher and Research Lab Lead (<em>Applied AI in Services</em>) in the Digital Service Innovation group (WIN / KSRI) at Karlsruhe Institute of Technology (KIT). In March 2026, I received my Ph.D. (<em>Dr. rer. pol.</em>, <em>summa cum laude</em>) on mental models and data contextualization in human&ndash;AI collaboration. From January to April 2027, I will be a visiting researcher at EPFL hosted by Prof. Kenneth Holstein.
    </p>

    <div class="hero__links" aria-label="Academic links">
      <a class="profile-link" href="mailto:{{ site.author.email }}">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
        <span>Email</span>
      </a>
      <a class="profile-link" href="{{ site.author.googlescholar }}" rel="noopener noreferrer" target="_blank">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>
        <span>Google Scholar</span>
      </a>
      <a class="profile-link" href="{{ site.author.orcid }}" rel="noopener noreferrer" target="_blank">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 10v6"/><circle cx="8" cy="7" r="0.5" fill="currentColor"/><path d="M12 10h2.5a3 3 0 0 1 0 6H12z"/></svg>
        <span>ORCID</span>
      </a>
      <a class="profile-link" href="https://github.com/{{ site.author.github }}" rel="noopener noreferrer" target="_blank">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/></svg>
        <span>GitHub</span>
      </a>
      <a class="profile-link" href="https://www.linkedin.com/in/{{ site.author.linkedin }}" rel="noopener noreferrer" target="_blank">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/></svg>
        <span>LinkedIn</span>
      </a>
    </div>
  </div>

  <figure class="hero__portrait">
    <div class="hero__portrait-frame">
      <img src="{{ '/images/profile-opt.jpg' | relative_url }}" alt="Dr. Joshua Holstein" width="720" height="900" fetchpriority="high">
    </div>
    <figcaption class="hero__portrait-caption">
      Karlsruhe, Germany &middot; Visiting EPFL, Jan&ndash;Apr 2027
    </figcaption>
  </figure>
</section>

<aside class="editorial-callout" aria-label="Collaboration">
  <p class="editorial-callout__text">
    <strong>Interested in collaborating?</strong> I am always open to research collaborations, invited talks, and student theses on human&ndash;AI interaction, uncertainty, incentives, and organizational AI systems.
  </p>
  <a class="btn btn--primary" href="mailto:{{ site.author.email }}">Get in touch</a>
</aside>

<section class="section-block" aria-labelledby="agenda-heading">
  <div class="section-head">
    <span class="section-head__num">01</span>
    <h2 id="agenda-heading" class="section-head__title">Research Agenda</h2>
    <span class="section-head__rule" aria-hidden="true"></span>
  </div>
  <p class="section-intro">
    My work sits at the intersection of Information Systems and Human&ndash;Computer Interaction. Combining behavioral experiments, formal models, and design science, I study three interdependent conditions for complementary human&ndash;AI collaboration.
  </p>

  <div class="pillars-grid">
    <article class="pillar">
      <p class="pillar__kicker">Pillar 01 &middot; Information</p>
      <h3 class="pillar__title">Knowing When to Rely on Whom</h3>
      <p class="pillar__subtitle">Uncertainty, context, and mental models</p>
      <p class="pillar__desc">
        Studying how aleatoric vs. epistemic uncertainty, data contextualization, and inaccurate explanations shape human reliance and domain mental models.
      </p>
      <div class="pillar__refs">
        <a href="{{ '/publication/uncertainty_human_ai' | relative_url }}">TOCHI &rsquo;25</a>
        <a href="{{ '/publication/contextual_information' | relative_url }}">CSCW &rsquo;25</a>
        <a href="{{ '/publication/misinformation_effect_xai' | relative_url }}">IJHCI &rsquo;25</a>
      </div>
    </article>

    <article class="pillar">
      <p class="pillar__kicker">Pillar 02 &middot; Incentives</p>
      <h3 class="pillar__title">Rewarding the Human Contribution</h3>
      <p class="pillar__subtitle">Utility models and incentive alignment</p>
      <p class="pillar__desc">
        Demonstrating why prevailing reward structures induce rational overreliance, and designing accuracy-contingent incentives that restore human&ndash;AI complementarity.
      </p>
      <div class="pillar__refs">
        <a href="{{ '/publication/incentive_alignment_hai' | relative_url }}">FAccT &rsquo;26</a>
        <a href="{{ '/publication/hendriks2026thinking' | relative_url }}">ECIS &rsquo;26</a>
      </div>
    </article>

    <article class="pillar">
      <p class="pillar__kicker">Pillar 03 &middot; Skills</p>
      <h3 class="pillar__title">Retaining Task Expertise</h3>
      <p class="pillar__subtitle">Reflection, friction, and long-term capability</p>
      <p class="pillar__desc">
        Investigating how reliance feedback and deliberate friction in generative AI protect independent critical thinking and prevent deskilling over repeated use.
      </p>
      <div class="pillar__refs">
        <a href="{{ '/publication/think_once_reflect_twice' | relative_url }}">arXiv &rsquo;26</a>
        <a href="{{ '/publication/From_Consumption_to_Collaborat' | relative_url }}">CHI &rsquo;25 Workshop</a>
      </div>
    </article>
  </div>
</section>

<section class="section-block" aria-labelledby="selected-pubs-heading">
  <div class="section-head">
    <span class="section-head__num">02</span>
    <h2 id="selected-pubs-heading" class="section-head__title">Selected Publications</h2>
    <span class="section-head__rule" aria-hidden="true"></span>
    <a class="section-head__action" href="{{ '/publications/' | relative_url }}">All {{ site.publications.size }} papers &rarr;</a>
  </div>

  {% assign featured_pubs = site.publications | where: "featured", true | sort: "date" | reverse %}
  <div class="featured-grid">
    {% for post in featured_pubs limit:3 %}
      <article class="featured-card">
        {% if post.header.teaser %}
          <a class="featured-card__mat" href="{{ post.url | relative_url }}" aria-hidden="true" tabindex="-1">
            <img src="{{ post.header.teaser | prepend: '/images/' | relative_url }}" alt="" loading="lazy">
          </a>
        {% endif %}
        <p class="featured-card__meta">
          {% if post.category == 'manuscripts' %}
            <span class="tag tag--journal">Journal</span>
          {% elsif post.category == 'conferences' %}
            <span class="tag tag--conference">Conference</span>
          {% else %}
            <span class="tag tag--preprint">Preprint</span>
          {% endif %}
          <span>{{ post.venue }} &middot; {{ post.date | date: "%Y" }}</span>
        </p>
        <h3 class="featured-card__title">
          <a href="{{ post.url | relative_url }}">{{ post.title }}</a>
        </h3>
        {% if post.excerpt and post.excerpt != "Automatically imported publication." %}
          <p class="featured-card__excerpt">{{ post.excerpt }}</p>
        {% endif %}
        <div class="featured-card__links">
          <a href="{{ post.url | relative_url }}">Details</a>
          {% if post.paperurl %}
            <a href="{{ post.paperurl }}" rel="noopener noreferrer" target="_blank">Paper &#8599;</a>
          {% endif %}
        </div>
      </article>
    {% endfor %}
  </div>
</section>

<section class="section-block" aria-labelledby="news-heading">
  <div class="section-head">
    <span class="section-head__num">03</span>
    <h2 id="news-heading" class="section-head__title">Recent News</h2>
    <span class="section-head__rule" aria-hidden="true"></span>
  </div>

  <ul class="news-list">
    <li class="news-item">
      <span class="news-item__date">Nov 2026</span>
      <p class="news-item__text">Serving as Area Chair for <strong>ACM FAccT 2027</strong> and Demo Chair for <strong>WI 2027</strong> (with Niklas K&uuml;hl).</p>
    </li>
    <li class="news-item">
      <span class="news-item__date">Oct 2026</span>
      <p class="news-item__text">Released new preprint <a href="{{ '/publication/think_once_reflect_twice' | relative_url }}"><em>Think Once, Reflect Twice: How Feedback Shapes Human&ndash;AI Collaboration</em></a> on arXiv.</p>
    </li>
    <li class="news-item">
      <span class="news-item__date">Aug 2026</span>
      <p class="news-item__text">Accepted an invitation to visit <strong>EPFL</strong> as a visiting researcher hosted by Prof. Kenneth Holstein (Jan&ndash;Apr 2027).</p>
    </li>
    <li class="news-item">
      <span class="news-item__date">Jun 2026</span>
      <p class="news-item__text"><a href="{{ '/publication/incentive_alignment_hai' | relative_url }}"><em>When Thinking Pays Off: Incentive Alignment for Human&ndash;AI Collaboration</em></a> accepted at <strong>ACM FAccT 2026</strong>.</p>
    </li>
    <li class="news-item">
      <span class="news-item__date">Mar 2026</span>
      <p class="news-item__text">Defended my Ph.D. dissertation (<em>summa cum laude</em>) and started as Postdoctoral Researcher &amp; Research Lab Lead at KIT.</p>
    </li>
    <li class="news-item">
      <span class="news-item__date">Jan 2026</span>
      <p class="news-item__text"><a href="{{ '/publication/Data_Understanding_for_Data-Ce' | relative_url }}"><em>Data Understanding for Data-Centric AI</em></a> published in <strong>Business &amp; Information Systems Engineering</strong>, and <a href="{{ '/publication/hendriks2026thinking' | relative_url }}"><em>Thinking About The Consequences</em></a> accepted at <strong>ECIS 2026</strong>.</p>
    </li>
    <li class="news-item">
      <span class="news-item__date">Dec 2025</span>
      <p class="news-item__text"><a href="{{ '/publication/uncertainty_human_ai' | relative_url }}"><em>Balancing the Unknown</em></a> published in <strong>ACM TOCHI</strong> and selected for presentation at CHI &rsquo;26.</p>
    </li>
  </ul>

  <details class="news-archive">
    <summary>Earlier news (2023&ndash;2025)</summary>
    <ul class="news-list">
      <li class="news-item">
        <span class="news-item__date">Nov 2025</span>
        <p class="news-item__text"><a href="{{ '/publication/misinformation_effect_xai' | relative_url }}"><em>Don&rsquo;t be fooled: The misinformation effect of explanations in human&ndash;AI collaboration</em></a> published in <strong>IJHCI</strong>.</p>
      </li>
      <li class="news-item">
        <span class="news-item__date">Oct 2025</span>
        <p class="news-item__text">Three papers accepted at <strong>ICIS 2025</strong>: Mental Models in Human&ndash;AI Collaboration, Data Quality Challenges in RAG, and Multi-Actor Data Sharing Ecosystems.</p>
      </li>
      <li class="news-item">
        <span class="news-item__date">Oct 2024</span>
        <p class="news-item__text"><a href="{{ '/publication/ai_assistants_novices' | relative_url }}"><em>Designing AI Assistants for Novices</em></a> accepted at <strong>HICSS 2025</strong> (Best Paper Nominee).</p>
      </li>
      <li class="news-item">
        <span class="news-item__date">May 2024</span>
        <p class="news-item__text"><a href="{{ '/publication/data_understanding_framework' | relative_url }}"><em>Understanding Data Understanding</em></a> accepted at <strong>ECIS 2024</strong>.</p>
      </li>
      <li class="news-item">
        <span class="news-item__date">Jan 2024</span>
        <p class="news-item__text">Accepted to the <strong>ACM IUI &rsquo;24 Doctoral Consortium</strong>.</p>
      </li>
    </ul>
  </details>
</section>
