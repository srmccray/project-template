import * as path from "node:path";
import * as cdk from "aws-cdk-lib";
import * as logs from "aws-cdk-lib/aws-logs";
import {
  ApiMonitoring,
  createApiRepository,
  createContainerFunction,
  createEdgeRouting,
  createSiteBucket,
  emitStandardOutputs,
} from "@srmccray/platform-cdk";
import type { Construct } from "constructs";

export const SERVICE_NAME = "project-template";
export const STACK_ID = "ProjectTemplateStack";
export const GITHUB_REPO = "srmccray/project-template";
export const SITE_COOKIE = "pt_site";
export const SIGN_IN_PATH = "/api/v1/auth/resume";

export interface ServiceStackProps extends cdk.StackProps {
  readonly stage?: string;
  readonly ssmParameterPrefix: string;
  readonly domainName?: string;
  readonly hostedZoneName?: string;
  readonly hostedZoneId?: string;
  readonly certificateArn?: string;
  readonly alertEmail?: string;
  readonly firstDeploy?: boolean;
  readonly enableViewerGate?: boolean;
}

/**
 * Serverless SPA + ARM64 Container Lambda stack composed from SHA-pinned
 * @srmccray/platform-cdk defaults (ADR-0015, ADR-0017).
 */
export class ServiceStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props: ServiceStackProps) {
    super(scope, id, props);
    const stage = (props.stage ?? "prod").trim().toLowerCase() || "prod";
    const prefix = props.ssmParameterPrefix.replace(/\/+$/, "");
    const domainName = props.domainName || undefined;
    const enableViewerGate = props.enableViewerGate ?? true;

    const siteBucket = createSiteBucket(this);
    const repository = createApiRepository(this, { serviceName: SERVICE_NAME, stage });
    const { fn, liveAlias } = createContainerFunction(this, {
      serviceName: SERVICE_NAME,
      stage,
      code: props.firstDeploy
        ? { kind: "asset", directory: path.join(__dirname, "..", "..") }
        : { kind: "ecr", repository, tagOrDigest: "latest" },
      repository,
      logging: { kind: "log-group", retention: logs.RetentionDays.TWO_WEEKS },
      environment: {
        ENVIRONMENT: "prod",
        AUTH_MODE: enableViewerGate ? "owner-private" : "multi-user",
        SSM_PARAMETER_PREFIX: `${prefix}/`,
        IDENTITY_ISSUER: "https://auth.stephenmccray.com",
        IDENTITY_CLIENT_ID: `${SERVICE_NAME}-web`,
        COOKIE_PREFIX: "pt",
        SITE_COOKIE_NAME: SITE_COOKIE,
        ...(domainName ? { PUBLIC_BASE_URL: `https://${domainName}` } : {}),
      },
      ssmParameterPrefix: prefix,
    });

    const edge = createEdgeRouting(this, {
      serviceName: SERVICE_NAME,
      stage,
      siteBucket,
      apiHandler: liveAlias,
      domainName,
      hostedZoneName: props.hostedZoneName,
      hostedZoneId: props.hostedZoneId,
      certificateArn: props.certificateArn,
      ...(enableViewerGate
        ? {
            viewerGate: {
              signInPath: SIGN_IN_PATH,
              cookieName: SITE_COOKIE,
            },
          }
        : {}),
    });

    new ApiMonitoring(this, "Monitoring", {
      serviceName: SERVICE_NAME,
      stage,
      apiFunction: fn,
      httpApi: edge.httpApi,
      alertEmail: props.alertEmail || undefined,
    });

    emitStandardOutputs(this, {
      siteBucket,
      distribution: edge.distribution,
      fn,
      repository,
      httpApi: edge.httpApi,
      domainName,
    });

    if (edge.viewerGate) {
      new cdk.CfnOutput(this, "SiteKeyValueStoreArn", {
        description: "Site cookie signing keys; python -m identity_client.site_key_ops sync writes them.",
        value: edge.viewerGate.keyValueStore.keyValueStoreArn,
      });
    }
  }
}
