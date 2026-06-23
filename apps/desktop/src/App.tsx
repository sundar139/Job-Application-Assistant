function App(): JSX.Element {
  return (
    <main className="min-h-screen bg-surface-base text-slate-100">
      <section className="mx-auto flex min-h-screen max-w-6xl items-center justify-center px-6 py-10">
        <div className="w-full max-w-2xl rounded-xl border border-surface-border bg-surface-panel p-8 shadow-lg shadow-black/40">
          <h1 className="text-3xl font-semibold tracking-tight">Job Application Assistant</h1>
          <p className="mt-4 text-sm text-slate-300">
            Desktop workspace initialized with Electron, React, TypeScript, and Tailwind.
          </p>
        </div>
      </section>
    </main>
  );
}

export default App;
