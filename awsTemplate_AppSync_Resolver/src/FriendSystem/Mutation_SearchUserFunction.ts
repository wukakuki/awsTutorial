import {Context, util} from '@aws-appsync/utils';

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

interface Result extends Record<string, any> {
    users: User[],
    nextToken: string,
}

export type SendFriendRequestContext<
    TArgs extends Record<string, any> = SendFriendRequest,
    TStash extends Record<string, any> = SendFriendRequest_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = Result,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

export function request(ctx: SendFriendRequestContext) {
    return {
        operation: 'Invoke',
        payload: {
            hint: ctx.arguments.toUser,
            nextToken: "",
        }
    }
}

export function response(ctx: SendFriendRequestContext) {
    let result: {
        count: number;
        users: User[],
        nextToken: string;
    } = {
        count: 0,
        users: [],
        nextToken: "",
    }
    if (ctx.error) {
        result.count = 0;
        util.error(ctx.error.message, ctx.error.type)
    } else {
        if (ctx.result.users == null) {
            result.count = 0;
            util.error("can't get previous result. please contact dev. ", "InternalError");
        } else {
            if (ctx.result.users.length == 0) {
                util.error("Hm, didn't work. Please double check the username is correct. ", "NotExists")
            } else if (ctx.result.users.length > 1) {
                util.error("more than one username found with ${ctx.args.toUser}, please contact dev. ", "InternalError")
            }
            ctx.stash.user = ctx.result.users[0];
            result = {
                count: ctx.result.users.length,
                users: ctx.result.users,
                nextToken: ctx.result.nextToken,
            }
        }
    }

    return result;
}