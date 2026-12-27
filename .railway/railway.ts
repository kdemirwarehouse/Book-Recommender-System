import { defineRailway, github, project, service } from "railway/iac";

export default defineRailway(() => {
  const api = service("api", {
    source: github("kdemirwarehouse/Book-Recommender-System", { branch: "main" }),
    build: {
      builder: "DOCKERFILE",
      dockerfilePath: "backend/Dockerfile",
      watchPatterns: ["backend/**", "data/raw/**", ".dockerignore"],
    },
    deploy: {
      healthcheckPath: "/health",
      healthcheckTimeout: 60,
      restartPolicyType: "ON_FAILURE",
      restartPolicyMaxRetries: 3,
      // Stops the service while nobody uses it. The next request wakes it.
      sleepApplication: true,
    },
  });

  return project("shelfmate", { resources: [api] });
});
