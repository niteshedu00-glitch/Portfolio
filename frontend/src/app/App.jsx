import { useEffect, useState } from "react";
import ParticleField from "../components/common/ParticleField.jsx";
import { portfolioApi } from "../services/api-client.js";

const ArrowUpRight = () => (
  <svg aria-hidden="true" viewBox="0 0 16 16" className="arrow-icon">
    <path d="M3 13 13 3M4 3h9v9" fill="none" stroke="currentColor" strokeWidth="1.5" />
  </svg>
);

function App() {
  const [content, setContent] = useState({
    projects: [],
    experience: [],
    skills: [],
  });
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [contactStatus, setContactStatus] = useState({ kind: "", text: "" });
  const [sending, setSending] = useState(false);

  const loadPortfolio = async () => {
    setLoading(true);
    setLoadError("");
    try {
      const [projects, experience, skills] = await Promise.all([
        portfolioApi.getProjects(),
        portfolioApi.getExperience(),
        portfolioApi.getSkills(),
      ]);
      setContent({ projects, experience, skills });
    } catch (error) {
      setLoadError(error.message || "Portfolio content could not be loaded.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPortfolio();
  }, []);

  const handleContact = async (event) => {
    event.preventDefault();
    setSending(true);
    setContactStatus({ kind: "", text: "" });
    const form = event.currentTarget;
    const values = new FormData(form);

    try {
      await portfolioApi.sendContact({
        name: values.get("name"),
        email: values.get("email"),
        message: values.get("message"),
      });
      form.reset();
      setContactStatus({
        kind: "success",
        text: "Thanks for reaching out. Your message is in my inbox.",
      });
    } catch (error) {
      setContactStatus({
        kind: "error",
        text: error.message || "Your message could not be sent. Please try again.",
      });
    } finally {
      setSending(false);
    }
  };

  return (
    <>
      <ParticleField />
      <div className="page-glow page-glow-one" aria-hidden="true" />
      <div className="page-glow page-glow-two" aria-hidden="true" />
      <header className="site-header">
        <a className="brand" href="#home" aria-label="Nitesh Verma, home">
          NV<span>.</span>
        </a>
        <nav aria-label="Main navigation">
          <a href="#work">Work</a>
          <a href="#about">About</a>
          <a className="nav-contact" href="#contact">
            Let&apos;s talk <ArrowUpRight />
          </a>
        </nav>
      </header>

      <main>
        <section className="hero section-wrap" id="home">
          <div className="hero-copy">
            <p className="eyebrow"><span className="status-dot" /> AVAILABLE FOR WHAT&apos;S NEXT</p>
            <h1>
              I build things
              <br />
              <span className="gradient-text">that think.</span>
            </h1>
            <p className="hero-description">
              Hey, I&apos;m Nitesh — an AI &amp; full stack developer turning
              ambitious ideas into useful, thoughtful products.
            </p>
            <div className="hero-actions">
              <a className="button button-primary" href="#work">
                Explore my work <ArrowUpRight />
              </a>
              <a className="text-link" href="mailto:nitesh.edu00@gmail.com">
                Get in touch
              </a>
            </div>
            <div className="hero-meta">
              <span>BASED IN INDIA</span>
              <span className="meta-line" />
              <span>PYTHON · AI · FULL STACK</span>
            </div>
          </div>
          <div className="orb-wrap" aria-hidden="true">
            <div className="orb-orbit orbit-one" />
            <div className="orb-orbit orbit-two" />
            <div className="orb">
              <div className="orb-core" />
            </div>
            <div className="orb-label label-ai">AI / AGENTS</div>
            <div className="orb-label label-api">API / SYSTEMS</div>
            <div className="orb-label label-code">CODE / CRAFT</div>
          </div>
          <div className="scroll-cue"><span /> SCROLL TO EXPLORE</div>
        </section>

        <section className="work-section section-wrap" id="work">
          <div className="section-heading">
            <div>
              <p className="eyebrow">SELECTED WORK <span>· 01—04</span></p>
              <h2>Ideas, made real.</h2>
            </div>
            <p className="section-note">
              A few experiments and products at the intersection of AI and
              everyday utility.
            </p>
          </div>
          {loadError && (
            <div className="load-error" role="alert">
              <span>{loadError}</span>
              <button onClick={loadPortfolio} type="button">Try again</button>
            </div>
          )}
          {loading ? (
            <p className="loading-note" aria-live="polite">Loading portfolio…</p>
          ) : !loadError && (
            <div className="project-grid">
              {content.projects.map((project, index) => (
                <article className={`project-card project-card-${index % 4}`} key={project.id}>
                  <div className="project-topline">
                    <span>0{index + 1}</span>
                    <span className="project-mark">{["✳", "◌", "{ }", "↗"][index % 4]}</span>
                  </div>
                  <h3>{project.name}</h3>
                  <p className="project-summary">{project.summary}</p>
                  <div className="technology-list">
                    {project.technologies.map((technology) => (
                      <span key={technology}>{technology}</span>
                    ))}
                  </div>
                  <div className="project-links">
                    {project.demo_url && (
                      <a href={project.demo_url} target="_blank" rel="noreferrer">
                        Live demo <ArrowUpRight />
                      </a>
                    )}
                    {project.source_url && (
                      <a href={project.source_url} target="_blank" rel="noreferrer">
                        Source <ArrowUpRight />
                      </a>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>

        <section className="about-section section-wrap" id="about">
          <div className="about-intro">
            <p className="eyebrow">A LITTLE ABOUT ME <span>· 02</span></p>
            <h2>
              Curious by nature.
              <br />
              <span className="muted-heading">Builder by choice.</span>
            </h2>
            <p className="about-copy">
              I enjoy the whole journey — from exploring a messy problem to
              shipping a clean, dependable solution. Lately, that means building
              intelligent tools with language models and the systems around them.
            </p>
            <a className="text-link" href="https://github.com/niteshedu00-glitch" target="_blank" rel="noreferrer">
              More on GitHub <ArrowUpRight />
            </a>
          </div>
          <div className="about-details">
            <div className="detail-block">
              <p className="eyebrow">THE TOOLKIT</p>
              {loading ? (
                <p className="loading-note">Loading skills…</p>
              ) : (
                <div className="skill-cloud">
                  {content.skills.map((skill) => (
                    <span key={skill.id}>{skill.name}</span>
                  ))}
                </div>
              )}
            </div>
            <div className="detail-block journey-block">
              <p className="eyebrow">THE JOURNEY</p>
              {loading ? (
                <p className="loading-note">Loading experience…</p>
              ) : (
                <div className="timeline">
                  {content.experience.map((item) => (
                    <article className="timeline-item" key={item.id}>
                      <span className="timeline-period">{item.period}</span>
                      <h3>{item.role} <span>· {item.organization}</span></h3>
                      <p>{item.details}</p>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </div>
        </section>

        <section className="contact-section section-wrap" id="contact">
          <div className="contact-copy">
            <p className="eyebrow">HAVE A GOOD ONE IN MIND? <span>· 03</span></p>
            <h2>Let&apos;s make<br /><span className="gradient-text">it happen.</span></h2>
            <p>Have an idea, an interesting challenge, or just want to say hi?</p>
            <a className="contact-email" href="mailto:nitesh.edu00@gmail.com">
              nitesh.edu00@gmail.com <ArrowUpRight />
            </a>
            <a className="social-link" href="https://github.com/niteshedu00-glitch" target="_blank" rel="noreferrer">
              GITHUB <ArrowUpRight />
            </a>
          </div>
          <form className="contact-form" onSubmit={handleContact}>
            <label>
              YOUR NAME
              <input autoComplete="name" name="name" minLength="2" maxLength="100" placeholder="How should I call you?" required />
            </label>
            <label>
              EMAIL ADDRESS
              <input autoComplete="email" name="email" type="email" maxLength="254" placeholder="you@example.com" required />
            </label>
            <label>
              WHAT&apos;S ON YOUR MIND?
              <textarea name="message" minLength="10" maxLength="5000" placeholder="Tell me a little about it..." rows="4" required />
            </label>
            <button className="button button-primary submit-button" disabled={sending} type="submit">
              {sending ? "Sending…" : "Send message"} <ArrowUpRight />
            </button>
            {contactStatus.text && (
              <p className={`form-status ${contactStatus.kind}`} role="status">
                {contactStatus.text}
              </p>
            )}
          </form>
        </section>
      </main>

      <footer className="site-footer section-wrap">
        <a className="brand" href="#home">NV<span>.</span></a>
        <p>DESIGNED &amp; BUILT WITH INTENTION</p>
        <span>© {new Date().getFullYear()} NITESH VERMA</span>
      </footer>
    </>
  );
}

export default App;
