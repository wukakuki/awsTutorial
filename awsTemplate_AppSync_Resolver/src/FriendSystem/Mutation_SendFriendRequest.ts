import {AppSyncIdentityCognito, AppSyncIdentityIAM, Context, util} from '@aws-appsync/utils';

interface SendFriendRequest extends Record<string, any> {
    toUser: string;
}

interface UserAttribute {
    Name: string,
    Value: string,
}

interface User {
    Username: string,
    Attributes: UserAttribute[],
}

interface SendFriendRequest_Stash extends Record<string, any> {
    identityValue: string;
    user: User;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

interface Friend extends Record<string, any> {
    fromUser: string;
    toUser: string;
    friendStatus: String;
    createdAt: number;
    updatedAt: number;
}

export type SendFriendRequestContext<
    TArgs extends Record<string, any> = SendFriendRequest,
    TStash extends Record<string, any> = SendFriendRequest_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = Friend,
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

export function request(ctx: SendFriendRequestContext) {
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
            let identity: AppSyncIdentityIAM = ctx.identity as AppSyncIdentityIAM;
            // @caution: this will be sub id instead of username
            ctx.stash.identityValue =
                identity.cognitoIdentityAuthProvider.includes(":CognitoSignIn:") ?
                    identity.cognitoIdentityAuthProvider.split(':CognitoSignIn:')[1] :
                    null;
            break;
        }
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

    if (ctx.stash.identityValue == ctx.arguments.toUser) {
        util.error("you can't send friend request to yourself.", "invalid parameter")
    }

    return {};
}

export function response(ctx: SendFriendRequestContext) {
    if (ctx.error) {
        util.error(ctx.error.message, ctx.error.type)
    }
    return ctx.prev.result;
}