import * as cdk from "aws-cdk-lib";
import { GitHubOidcRoleStack, resolveStage } from "@srmccray/platform-cdk";
import { GITHUB_REPO, SERVICE_NAME, STACK_ID, ServiceStack } from "../lib/service-stack";

const app = new cdk.App();
const context = (key: string, envVar: string): string | undefined =>
  String(app.node.tryGetContext(key) ?? process.env[envVar] ?? "").trim() || undefined;

const { stage, nameSuffix } = resolveStage(context("stage", "STAGE"));
const env = {
  account: process.env.CDK_DEFAULT_ACCOUNT ?? "123456789012",
  region: "us-east-1",
};

new ServiceStack(app, `${STACK_ID}${nameSuffix}`, {
  env,
  stage,
  ssmParameterPrefix: `/${SERVICE_NAME}/${stage}`,
  domainName: context("domainName", "DOMAIN_NAME"),
  hostedZoneName: context("hostedZoneName", "HOSTED_ZONE_NAME"),
  hostedZoneId: context("hostedZoneId", "HOSTED_ZONE_ID"),
  certificateArn: context("certificateArn", "ACM_CERTIFICATE_ARN"),
  alertEmail: context("alertEmail", "ALERT_EMAIL"),
  firstDeploy: context("firstDeploy", "FIRST_DEPLOY") === "true",
});

if (stage === "prod") {
  new GitHubOidcRoleStack(app, `${STACK_ID}OidcRoles`, {
    env,
    serviceName: SERVICE_NAME,
    githubRepo: GITHUB_REPO,
    stackNamePrefix: STACK_ID,
    ssmParameterPrefix: `${SERVICE_NAME}/prod`,
  });
}
