import tailwindcss from "tailwindcss"

export default {
  css: { postcss: { plugins: [
    tailwindcss({ content: ["./index.html", "./src/**/*.{js,jsx}"] })
  ] } }
}
