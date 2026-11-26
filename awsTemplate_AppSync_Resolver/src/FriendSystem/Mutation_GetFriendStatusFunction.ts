import {Context, util} from '@aws-appsync/utils';

interface UserAttribute {
    Name: string,
    Value: string,
}

interface User {
    Username: string,
    Attributes: UserAttribute[],
}

interface FriendRequest_Stash extends Record<string, any> {
    identityValue: string;
    user: User;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

interface Prev extends Record<string, any> {
    users: User[],
    nextToken: string,
}

interface Result extends Record<string, any> {
    friendStatus: string;
}

export type FriendRequestContext<
    TArgs extends Record<string, any> = any,
    TStash extends Record<string, any> = FriendRequest_Stash,
    TPrev extends Record<string, any> | undefined = Prev,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = Result,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

export function request(ctx: FriendRequestContext) {
    return {
        operation: 'Invoke',
        payload: {
            fromUser: ctx.stash.identityValue,
            toUser: ctx.stash.user.Username,
        }
    }
}

export function response(ctx: FriendRequestContext) {
    let result: {
        friendStatus: string;
    } = {
        friendStatus: "",
    }
    if (ctx.error) {
        result.friendStatus = 'none or rejected';
        util.error(ctx.error.message, ctx.error.type)
    } else {
        result = ctx.result;
        ctx.stash.friendStatus = ctx.result.friendStatus;
    }

    return result;
}