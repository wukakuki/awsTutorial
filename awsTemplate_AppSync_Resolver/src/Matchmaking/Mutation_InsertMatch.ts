/**
 * Copyright (C) Siqi.Wu 2026 - All Rights Reserved
 * Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026
**/

import {AppSyncIdentityCognito, AppSyncIdentityIAM, Context, util} from '@aws-appsync/utils';

interface Player {
    username: String;
    weapon: String;
}

interface Team {
    red: [Player];
    blue: [Player];
}

interface InsertMatch extends Record<string, any> {
    gameSessionId: string;
    team: [Team];
}

interface InsertMatch_Stash extends Record<string, any> {
    identityValue: string;
    createdAt: number;
    updatedAt: number;
}

export type InsertMatchContext<
    TArgs extends Record<string, any> = InsertMatch,
    TStash extends Record<string, any> = InsertMatch_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = any,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

const COGNITO_KEYS = [
    // 'sourceIp',
    // 'username',
    'sub',
    'issuer',
    // 'claims',
    // 'defaultAuthStrategy',
];
const IAM_KEYS = [
    'accountId',
    // 'cognitoIdentityPoolId',
    // 'cognitoIdentityId',
    // 'sourceIp',
    // 'username',
    'userArn',
    // 'cognitoIdentityAuthType',
    // 'cognitoIdentityAuthProvider',
];

export function request(ctx: InsertMatchContext) {
    // [Start] Set default values. **
    ctx.stash.createdAt = util.time.nowEpochSeconds()
    ctx.stash.updatedAt = util.time.nowEpochSeconds()
    // Automatically set the createdAt timestamp. **
    // [End] Set default values. **

    // [Start] Determine request authentication mode **
    let authMode: string | null = null;
    if (ctx.identity != null) {
        if (IAM_KEYS.every((key: string) => {
            return ctx.identity != null && typeof ctx.identity[key] === "string";
        })) {
            authMode = "IAM"
        }
        if (COGNITO_KEYS.every((key: string) => {
            return ctx.identity != null && typeof ctx.identity[key] === "string";
        })) {
            authMode = "userPools"
        }
    }
    // [End] Determine request authentication mode **

    // [Start] Check authMode and execute owner/group checks **
    switch (authMode) {
        case 'IAM': {
            let allowedRoleName = ctx.env["AllowedRoleName"];
            let identity: AppSyncIdentityIAM = ctx.identity as AppSyncIdentityIAM;

            let parts: string[] = identity.userArn.split(":");
            if (parts.length < 6 || parts[2] != "sts") {
                util.unauthorized();
            }

            let resourceParts: string[] = parts[5].split("/");
            if (resourceParts.length < 3 || resourceParts[0] != "assumed-role") {
                util.unauthorized();
            }

            if (resourceParts[1] != allowedRoleName) {
                util.unauthorized();
            }

            // let usernameParts: string[] = identity.username.split(":");
            // if (usernameParts.length < 2) {
            //     util.unauthorized();
            // }
            //
            // if (usernameParts[1] != resourceParts[2]) {
            //     util.unauthorized();
            // }

            ctx.stash.identityValue = identity.username;
            break;
        }
        default: {
            util.unauthorized()
        }
    }
    // [End] Check authMode and execute owner/group checks **

    return {
        operation: 'Invoke',
        payload: {
            gameSessionId: ctx.args.gameSessionId,
            team: ctx.args.team
        }
    };
}

export function response(ctx: InsertMatchContext) {
    if (ctx.error) {
        util.error(ctx.error.message, ctx.error.type)
    }
    return true;
}