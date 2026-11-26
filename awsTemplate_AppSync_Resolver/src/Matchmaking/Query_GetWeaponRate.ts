/**
 * Copyright (C) Siqi.Wu 2026 - All Rights Reserved
 * Written by Siqi.Wu<lion547016@gmail.com>, Sept 2026
 **/

import {AppSyncIdentityCognito, AppSyncIdentityIAM, Context, util} from '@aws-appsync/utils';
import * as ddb from '@aws-appsync/utils/dynamodb';

interface GetWeaponRate extends Record<string, any> {
    weapon: string;
}

interface GetWeaponRate_Stash extends Record<string, any> {
    identityValue: string;
    createdAt: number;
    updatedAt: number;
}

interface GetWeaponRateResult extends Record<string, any> {
    item: {
        win: number,
        lose: number,
    }
}

export type GetWeaponRateContext<
    TArgs extends Record<string, any> = GetWeaponRate,
    TStash extends Record<string, any> = GetWeaponRate_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = GetWeaponRateResult,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

type TeamAssignment = {
    PlayerName_Weapon: string;
    GameSessionId: string;
    win: number;
    lose: number;
}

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

export function request(ctx: GetWeaponRateContext) {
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
        case 'userPools': {
            // No Static Group Authorization Rules **
            let isStaticGroupAuthorized = false;
            // No Dynamic Group Authorization Rules **
            let isDynamicGroupAuthorized = false;
            // [Start] Owner Authorization Checks **
            let isOwnerAuthorized = false;
            // Authorization rule: { allow: owner, ownerField: None, identityClaim: "cognito:username" } **
            let allowedOwners0: string | null = null;
            let identity: AppSyncIdentityCognito = ctx.identity as AppSyncIdentityCognito;
            let identityValue: string =
                identity.claims["username"] ?
                    identity.claims["username"] :
                    identity.claims["cognito:username"] ?
                        identity.claims["cognito:username"] :
                        "___xamznone____";
            if (typeof allowedOwners0 === "string") {
                if (allowedOwners0 === identityValue) {
                    ctx.stash.identityValue = identityValue;
                    isOwnerAuthorized = true;
                }
            } else if (allowedOwners0 == null) {
                ctx.stash.identityValue = identityValue;
                isOwnerAuthorized = true;
            }
            // [End] Owner Authorization Checks **

            // [Start] Throw if unauthorized **
            if (!(isStaticGroupAuthorized || isDynamicGroupAuthorized || isOwnerAuthorized)) {
                util.unauthorized()
            }
            // [End] Throw if unauthorized **
            break;
        }
        default: {
            util.unauthorized()
        }
    }
    // [End] Check authMode and execute owner/group checks **

    let index: string = ctx.env["WeaponIndex"];
    return ddb.get<TeamAssignment>({
        key: {
            PlayerName_Weapon: ctx.stash.identityValue + " " + ctx.args.weapon,
            GameSessionId: 'Metadata'
        }
    });
}

export function response(ctx: GetWeaponRateContext) {
    if (ctx.error) {
        util.error(ctx.error.message, ctx.error.type)
    }
    return ctx.result;
}