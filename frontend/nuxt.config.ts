export default defineNuxtConfig({
  compatibilityDate: "2026-11-30",
  devtools: { enabled: false },
  modules: ["@pinia/nuxt"],
  imports: {
    dirs: ["composables", "services"],
  },
  css: ["~/assets/css/main.css"],
  postcss: {
    plugins: {
      tailwindcss: {},
      autoprefixer: {},
    },
  },
  vite: {
    server: {
      allowedHosts: true,
      fs: {
        allow: [".."],
      },
    },
  },
  components: [{ path: "~/components", pathPrefix: false }],
  runtimeConfig: {
    apiBase: "http://localhost:8000/api",
    public: {
      apiBase: "http://localhost:8000/api",
      siteUrl: "http://localhost:3000",
      googleClientId: "",
    },
  },
  app: {
    head: {
      title: "Verdant — Good things, simply",
      meta: [
        { charset: "utf-8" },
        { name: "viewport", content: "width=device-width, initial-scale=1" },
        {
          name: "description",
          content: "A simple store with secure Xendit checkout.",
        },
      ],
      link: [
        { rel: "preconnect", href: "https://fonts.googleapis.com" },
        { rel: "preconnect", href: "https://fonts.gstatic.com", crossorigin: "" },
        {
          rel: "stylesheet",
          href: "https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap",
        },
      ],
    },
  },
});
