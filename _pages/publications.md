---
layout: archive
title: "Publications"
eyebrow: "Research Output"
subtitle: "Peer-reviewed journal articles, conference papers, workshops, and preprints on human–AI collaboration."
show_profile_links: true
permalink: /publications/
---

{% include base_path %}

{% assign featured_pubs = site.publications | where: "featured", true | sort: "date" | reverse %}
<section aria-labelledby="featured-pubs-label">
  <div class="section-head">
    <span class="section-head__num">01</span>
    <h2 id="featured-pubs-label" class="section-head__title">Featured Work</h2>
    <span class="section-head__rule" aria-hidden="true"></span>
  </div>

  <div class="featured-grid">
    {% for post in featured_pubs %}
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

{% assign all_pubs = site.publications | sort: "date" | reverse %}
{% assign journal_pubs = all_pubs | where: "category", "manuscripts" %}
{% assign conference_pubs = all_pubs | where: "category", "conferences" %}
{% assign preprint_pubs = all_pubs | where: "category", "preprints" %}

<section class="section-block" aria-labelledby="all-pubs-label">
  <div class="section-head">
    <span class="section-head__num">02</span>
    <h2 id="all-pubs-label" class="section-head__title">Complete Archive</h2>
    <span class="section-head__rule" aria-hidden="true"></span>
  </div>

  <div class="pub-toolbar" data-pub-filter>
    <div class="pub-filters" role="group" aria-label="Filter publications by category">
      <button type="button" class="filter-pill" data-category="all" aria-pressed="true">
        All <span class="filter-pill__count">{{ all_pubs.size }}</span>
      </button>
      <button type="button" class="filter-pill" data-category="manuscripts" aria-pressed="false">
        Journals <span class="filter-pill__count">{{ journal_pubs.size }}</span>
      </button>
      <button type="button" class="filter-pill" data-category="conferences" aria-pressed="false">
        Conferences &amp; Workshops <span class="filter-pill__count">{{ conference_pubs.size }}</span>
      </button>
      <button type="button" class="filter-pill" data-category="preprints" aria-pressed="false">
        Preprints <span class="filter-pill__count">{{ preprint_pubs.size }}</span>
      </button>
    </div>

    <div class="pub-search-wrap">
      <input
        type="search"
        class="pub-search"
        data-pub-search
        placeholder="Search title, author, venue..."
        aria-label="Filter publications by title, author, or venue"
      >
      <span class="pub-status" data-pub-status role="status" aria-live="polite">
        Showing {{ all_pubs.size }} of {{ all_pubs.size }}
      </span>
    </div>
  </div>

  {% assign pubs_by_year = all_pubs | group_by_exp: "post", "post.date | date: '%Y'" %}
  {% for year_group in pubs_by_year %}
    <div class="pub-year-group">
      <h3 class="pub-year-label">{{ year_group.name }}</h3>
      <div class="pub-year-list">
        {% for post in year_group.items %}
          {% assign uid = "p" | append: forloop.parentloop.index | append: "-" | append: forloop.index %}
          {% assign cat_label = "Publication" %}
          {% assign cat_class = "tag--neutral" %}
          {% if post.category == "manuscripts" %}
            {% assign cat_label = "Journal" %}
            {% assign cat_class = "tag--journal" %}
          {% elsif post.category == "conferences" %}
            {% assign cat_label = "Conference" %}
            {% assign cat_class = "tag--conference" %}
          {% elsif post.category == "preprints" %}
            {% assign cat_label = "Preprint" %}
            {% assign cat_class = "tag--preprint" %}
          {% endif %}
          {% assign authors_raw = post.citation | split: "(" | first | strip %}
          {% assign authors_fmt = authors_raw | replace: "Holstein, J.", "<span class='author-self'>Holstein, J.</span>" | replace: "Holstein,", "<span class='author-self'>Holstein</span>," %}
          {% assign raw_abs = post.content | strip_html | strip %}
          {% assign clean_abs = raw_abs | remove: "Download paper here" | remove: "Download preprint here" | strip %}

          <article
            class="pub-item"
            data-category="{{ post.category }}"
            data-search="{{ post.title | escape_once }} {{ authors_raw | escape_once }} {{ post.venue | escape_once }} {{ year_group.name }}"
          >
            <div class="pub-item__top">
              <span class="tag {{ cat_class }}">{{ cat_label }}</span>
              {% if post.venue %}
                <span class="pub-item__venue">{{ post.venue }}</span>
              {% endif %}
            </div>

            <h4 class="pub-item__title">
              <a href="{{ post.url | relative_url }}">{{ post.title }}</a>
            </h4>

            {% if authors_raw != "" %}
              <p class="pub-item__authors">{{ authors_fmt }}</p>
            {% endif %}

            <div class="pub-item__actions">
              {% if post.paperurl %}
                <a class="pub-action-link" href="{{ post.paperurl }}" rel="noopener noreferrer" target="_blank">
                  PDF / Paper <span aria-hidden="true">&#8599;</span>
                </a>
              {% endif %}

              {% if post.citation %}
                <span class="copy-wrap">
                  <button type="button" class="copy-btn-inline" command="--copy" commandfor="cite-{{ uid }}" aria-label="Copy citation for {{ post.title | escape_once }}">
                    <svg class="icon-copy" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
                    <svg class="icon-check" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>
                    <span>Copy Citation</span>
                  </button>
                  <span class="copy-tip" role="status"></span>
                </span>

                <span class="copy-wrap">
                  <button type="button" class="copy-btn-inline" command="--copy" commandfor="bib-{{ uid }}" aria-label="Copy BibTeX for {{ post.title | escape_once }}">
                    <svg class="icon-copy" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
                    <svg class="icon-check" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>
                    <span>BibTeX</span>
                  </button>
                  <span class="copy-tip" role="status"></span>
                </span>

                {% include pub-copy-targets.html pub=post uid=uid %}
              {% endif %}
            </div>

            {% if clean_abs.size > 80 %}
              <details class="pub-abstract">
                <summary>Abstract</summary>
                <p class="pub-abstract__body">{{ clean_abs }}</p>
              </details>
            {% endif %}
          </article>
        {% endfor %}
      </div>
    </div>
  {% endfor %}

  <div class="pub-empty" data-pub-empty hidden>
    <p style="margin-top: 0;">No publications match your current filter.</p>
    <button type="button" class="btn btn--secondary" data-pub-reset>Reset filters</button>
  </div>
</section>
