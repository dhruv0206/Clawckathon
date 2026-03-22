"use client";

import { useSession } from "@/lib/auth-client";
import Link from "next/link";
import { motion } from "framer-motion";
import { useState } from "react";
import { AuthModal } from "@/components/auth-modal";
import { Button } from "@/components/ui/button";

import { HeroDashboardPreview } from "@/components/ui/hero-dashboard-preview";
import { PublicHeader } from "@/components/public-header";
import { PublicFooter } from "@/components/public-footer";

// ─── Icons ──────────────────────────────────────────────────────────────────────

function ArrowRightIcon({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
    </svg>
  );
}


function CheckIcon({ className }: { className?: string }) {
  return (
    <svg className={className} fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
    </svg>
  );
}


// ─── Animation Variants ─────────────────────────────────────────────────────────

const fadeUp = {
  hidden: { opacity: 0, y: 24 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] as const } },
};

const stagger = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.08 } },
};


// ─── Page ───────────────────────────────────────────────────────────────────────

export default function Home() {
  const { data: session } = useSession();
  const [authOpen, setAuthOpen] = useState(false);

  return (
    <div className="min-h-screen bg-background">
      <PublicHeader />

      <main>
        {/* ── Hero ───────────────────────────────────────────────────────── */}
        <section className="relative overflow-hidden min-h-[calc(100vh-4rem)] border-b">
          {/* Subtle grid */}
          <div className="absolute inset-0 pointer-events-none opacity-[0.025]"
            style={{
              backgroundImage: "linear-gradient(var(--foreground) 1px, transparent 1px), linear-gradient(90deg, var(--foreground) 1px, transparent 1px)",
              backgroundSize: "60px 60px",
            }}
          />

          <div className="container mx-auto px-4 relative flex flex-col justify-center min-h-[calc(100vh-4rem)]">
            <div className="grid lg:grid-cols-[0.85fr_1.15fr] gap-8 lg:gap-10 items-center max-w-[1400px] mx-auto px-2">
              {/* Left: Content */}
              <motion.div initial="hidden" animate="visible" variants={stagger}>
                <motion.h1 variants={fadeUp}
                  className="text-4xl sm:text-5xl lg:text-[3.2rem] xl:text-6xl font-extrabold tracking-[-0.03em] leading-[1.1] mb-6"
                >
                  Voice agents that <span className="text-muted-foreground">call, text, and talk</span>
                </motion.h1>

                <motion.p variants={fadeUp}
                  className="max-w-lg text-lg text-muted-foreground leading-relaxed mb-8"
                >
                  Powered by ClawHouse, ClawdTalk, Resemble AI, and Telnyx. Create AI agents with real phone numbers and real voices — built at Clawckathon 2026.
                </motion.p>

                <motion.div variants={fadeUp} className="flex flex-wrap items-center gap-3 mb-8">
                  {session ? (
                    <Link href="/dashboard">
                      <Button size="lg" className="gap-2 h-11 px-6">
                        Go to Dashboard <ArrowRightIcon className="h-4 w-4" />
                      </Button>
                    </Link>
                  ) : (
                    <Button size="lg" className="gap-2 h-11 px-6" onClick={() => setAuthOpen(true)}>
                      Get Started Free <ArrowRightIcon className="h-4 w-4" />
                    </Button>
                  )}
                </motion.div>

                <motion.div variants={fadeUp} className="flex flex-wrap gap-x-6 gap-y-2 text-sm text-muted-foreground mb-8">
                  {["No credit card required", "Free & open source", "Deploy in 3 minutes"].map((t) => (
                    <span key={t} className="flex items-center gap-2">
                      <CheckIcon className="h-3.5 w-3.5 text-chart-2" />
                      {t}
                    </span>
                  ))}
                </motion.div>

                <motion.div variants={fadeUp} className="pt-6 border-t border-border/40">
                  <p className="text-[10px] font-mono uppercase tracking-widest text-muted-foreground/50 mb-3">Powered by</p>
                  <div className="flex flex-wrap items-center gap-4">
                    {["Resemble", "Telnyx", "ClawHouse", "ClawdTalk"].map((name) => (
                      <span key={name} className="text-xs font-medium text-muted-foreground px-3 py-1.5 rounded-full border border-border/50 bg-muted/30">
                        {name}
                      </span>
                    ))}
                  </div>
                </motion.div>
              </motion.div>

              {/* Right: Product Preview */}
              <motion.div
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 1, delay: 0.4, ease: [0.22, 1, 0.36, 1] }}
                className="relative lg:order-last"
              >
                <HeroDashboardPreview className="w-full" />
              </motion.div>
            </div>
          </div>
        </section>

        {/* ── How It Works ─────────────────────────────────────────────── */}
        <section className="border-b">
          <div className="container mx-auto px-4 py-24">
            <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, margin: "-80px" }} variants={stagger} className="text-center mb-16">
              <motion.p variants={fadeUp} className="text-xs font-mono uppercase tracking-widest text-muted-foreground mb-3">How It Works</motion.p>
              <motion.h2 variants={fadeUp} className="text-3xl sm:text-4xl lg:text-5xl font-bold tracking-tight mb-4">
                Voice agents in three steps
              </motion.h2>
            </motion.div>

            <div className="max-w-4xl mx-auto grid md:grid-cols-3 gap-8">
              {[
                { step: "1", title: "Create", desc: "Describe your agent in plain English. Pick a voice, set the personality, and add tools." },
                { step: "2", title: "Get a Number", desc: "Your agent gets a real phone number instantly. Anyone can call or text it, 24/7." },
                { step: "3", title: "Call & Manage", desc: "Talk to your agents, monitor live calls, read transcripts, and iterate from the dashboard." },
              ].map((item) => (
                <motion.div
                  key={item.step}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.5, delay: Number(item.step) * 0.1 }}
                  className="text-center"
                >
                  <div className="w-10 h-10 rounded-full border-2 border-primary/20 bg-primary/5 flex items-center justify-center mx-auto mb-4">
                    <span className="text-sm font-bold text-primary">{item.step}</span>
                  </div>
                  <h3 className="text-lg font-semibold mb-2">{item.title}</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">{item.desc}</p>
                </motion.div>
              ))}
            </div>

            {/* Channels & Tech */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="max-w-3xl mx-auto mt-16 pt-12 border-t border-border/40"
            >
              <p className="text-[10px] font-mono uppercase tracking-widest text-muted-foreground/50 text-center mb-6">Reach your agents anywhere</p>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                {[
                  { icon: "📞", title: "ClawdTalk", desc: "Call or text your agent on a real phone number via Telnyx" },
                  { icon: "💬", title: "Telegram", desc: "Chat with your agent directly in Telegram" },
                  { icon: "🎙️", title: "Resemble AI", desc: "Ultra-realistic cloned voices for every agent" },
                  { icon: "🌐", title: "Web", desc: "Talk to agents right from the browser" },
                  { icon: "🏠", title: "ClawHouse", desc: "Managed bot hosting with persistent memory and secure isolation" },
                  { icon: "📡", title: "Telnyx", desc: "Enterprise telephony powering all calls, SMS, and SIP" },
                ].map((ch) => (
                  <div key={ch.title} className="rounded-lg border border-border/50 bg-muted/20 p-4 text-center">
                    <span className="text-2xl block mb-2">{ch.icon}</span>
                    <p className="text-sm font-semibold mb-1">{ch.title}</p>
                    <p className="text-[11px] text-muted-foreground leading-relaxed">{ch.desc}</p>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>
        </section>

        {/* ── CTA ────────────────────────────────────────────────────────── */}
        <section>
          <div className="container mx-auto px-4 py-24">
            <motion.div
              initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }} transition={{ duration: 0.6 }}
              className="text-center max-w-2xl mx-auto"
            >
              <h2 className="text-3xl sm:text-4xl font-bold tracking-tight mb-4">
                Try it now
              </h2>
              <p className="text-lg text-muted-foreground mb-8">
                Create an account and deploy your first voice agent in minutes.
              </p>
              <div className="flex justify-center">
                {session ? (
                  <Link href="/dashboard">
                    <Button size="lg" className="gap-2 h-11 px-6">
                      Go to Dashboard <ArrowRightIcon className="h-4 w-4" />
                    </Button>
                  </Link>
                ) : (
                  <Button size="lg" className="gap-2 h-11 px-6" onClick={() => setAuthOpen(true)}>
                    Get Started Free <ArrowRightIcon className="h-4 w-4" />
                  </Button>
                )}
              </div>
            </motion.div>
          </div>
        </section>
      </main>

      <PublicFooter />
      <AuthModal open={authOpen} onOpenChange={setAuthOpen} defaultMode="sign-up" />
    </div>
  );
}
